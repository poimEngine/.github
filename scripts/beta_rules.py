#!/usr/bin/env python3
"""Audit beta branch protection. Use --apply-missing after enabling private-repo rules."""
import argparse
import json
import subprocess

ORG = "poimEngine"


def api(path, payload=None):
    command = ["gh", "api", path]
    if payload is not None:
        command += ["--method", "POST", "--input", "-"]
    done = subprocess.run(command, input=json.dumps(payload) if payload is not None else None,
                          text=True, capture_output=True)
    if done.returncode:
        raise RuntimeError(done.stderr.strip())
    return json.loads(done.stdout)


def desired_rules(name):
    refs = ["refs/heads/main", "refs/heads/staging"]
    production_review = {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": True,
        "require_code_owner_review": True,
        "require_last_push_approval": True,
        "required_review_thread_resolution": True,
        "allowed_merge_methods": ["merge"],
    }
    shared_review = dict(production_review)
    if name == "poimen":
        # Core maintains a separate main-only reviewer rule.
        shared_review = {
            "required_approving_review_count": 0,
            "required_review_thread_resolution": True,
        }
    checks = ["Beta branch policy"]
    if name == "poimen":
        checks = ["CI / required"]
    if name == "poimen-app":
        checks.append("Desktop checks")

    def check_rule(names, strict):
        return {"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": strict,
            "required_status_checks": [{"context": check, "integration_id": 15368}
                                       for check in names]}}

    branch = [{"type": "non_fast_forward"}, {"type": "deletion"},
              {"type": "pull_request", "parameters": shared_review}, check_rule(checks, True)]
    verification = ["Repository checks"]
    if name == "poimen":
        verification += ["macOS arm64", "Beta branch policy", "Linux build (x86_64-unknown-linux-gnu)",
                         "Linux build (x86_64-unknown-linux-musl)", "Network feature tests",
                         "Rust dependency policy"]
    rules = [
        ("Reviewed beta branches", "branch", refs, branch),
        ("Repository verification", "branch", refs, [check_rule(verification, False)]),
        ("Immutable beta tags", "tag", ["refs/tags/v*-beta.*"],
         [{"type": "update"}, {"type": "deletion"}]),
    ]
    if name == "poimen":
        rules.append(("Independent production review", "branch", ["refs/heads/main"],
                      [{"type": "pull_request", "parameters": production_review}]))
    return rules


def reconcile(name, apply):
    path = f"repos/{ORG}/{name}"
    # A missing or inaccessible branch must not count as protected.
    for ref in ("main", "staging"):
        api(f"{path}/git/ref/heads/{ref}")
    current = api(f"{path}/rulesets?includes_parents=true&per_page=100")
    for label,target,refs,rules in desired_rules(name):
        existing = next((r for r in current if r["name"] == label and r["source"] == f"{ORG}/{name}"), None)
        if not existing:
            if not apply:
                raise ValueError(f"missing {label}")
            existing = api(f"{path}/rulesets", {"name":label,"target":target,"enforcement":"active",
                "conditions":{"ref_name":{"include":refs,"exclude":[]}},"bypass_actors":[],"rules":rules})
        live = api(f"{path}/rulesets/{existing['id']}")
        if (live["enforcement"] != "active" or live["target"] != target or live.get("bypass_actors")
                or set(live["conditions"]["ref_name"]["include"]) != set(refs)
                or live["conditions"]["ref_name"]["exclude"]):
            raise ValueError(f"inspect scope or bypass settings for {label}")
        by_type = {r["type"]: r for r in live["rules"]}
        for want in rules:
            rule = by_type.get(want["type"])
            if rule is None:
                raise ValueError(f"missing {want['type']} in {label}")
            required = want.get("parameters", {})
            for key, value in required.items():
                actual = rule.get("parameters", {}).get(key)
                if key == "required_status_checks":
                    adequate = all(any(all(entry.get(k)==v for k,v in expected.items())
                        for entry in (actual or [])) for expected in value)
                elif key == "required_approving_review_count":
                    adequate = isinstance(actual,int) and actual >= value
                else:
                    adequate = actual == value
                if not adequate:
                    raise ValueError(f"inspect {label}: {key}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply-missing", action="store_true")
    args = parser.parse_args()
    repos = json.loads(subprocess.check_output(["gh","repo","list",ORG,"--limit","1000",
        "--json","name,isArchived"], text=True))
    failed = False
    for repo in sorted(repos, key=lambda v:v["name"]):
        if repo["isArchived"]:
            continue
        try:
            reconcile(repo["name"], args.apply_missing)
            print(f"{repo['name']}: branch and tag rules verified")
        except (RuntimeError, ValueError) as error:
            failed = True
            print(f"{repo['name']}: {error}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
