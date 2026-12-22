# Poimen

Run a coding agent on a feature, keep its tests open beside it, and come back to both after you close your terminal. **Poimen is a local-first workspace for developers who run AI coding agents in parallel.** It brings agent sessions, Git worktrees and task handoffs into one terminal UI.

Give an agent its own checkout when it needs to edit files. Use a second pane to inspect its changes or run a test. When another agent needs the result, send it a message with the branch or commit to review. You can follow the work from the TUI or automate the same workflow through the CLI and Rust SDK.

[Try your first session](https://github.com/poimEngine/poimen#try-poimen-on-linux) · [Browse the core](https://github.com/poimEngine/poimen) · [Find a place to contribute](#where-to-contribute)

## A feature and a fix, side by side

Suppose a bug report comes in while an agent is adding a feature. Start the fix in a second worktree. Each agent can edit and test its own checkout, and you can switch between their running terminals in the same workspace.

```mermaid
flowchart TD
    workspace["Your Poimen workspace"]
    workspace --> feature["Feature worktree"]
    workspace --> fix["Bug-fix worktree"]
    feature --> coder["Coding agent and feature tests"]
    fix --> debugger["Coding agent and regression test"]
    coder --> review["Review each branch when it is ready"]
    debugger --> review
```

Each terminal has a holder process that keeps its shell and screen alive when you detach. Reopen Poimen and the TUI reconnects to the live sessions. If you want to see how that works, the [core README](https://github.com/poimEngine/poimen#how-sessions-stay-alive) follows the path from a terminal window to its shell.

## Where to contribute

| If you work on… | Start here |
| --- | --- |
| Rust, terminals or developer tools | [Poimen core](https://github.com/poimEngine/poimen). Try the detach-and-reconnect example, reproduce a terminal issue, or improve the CLI, TUI or SDK. |
| Native desktop interfaces | [Poimen App issues](https://github.com/poimEngine/poimen-app/issues). Help shape the desktop workspace and how it connects to the core. |
| Coding-agent integrations | [Community adapters](https://github.com/poimEngine/poimen-adapters-community). Propose a provider manifest and describe how to launch the tool and recognize its state. |
| Technical writing | [Public documentation](https://github.com/poimEngine/poimen-docs). Try the first-session guide on your machine and tell us which step needs a better explanation or translation. |
| macOS packaging | [Homebrew tap](https://github.com/poimEngine/homebrew-tap). Help plan installation, upgrades and clean-install checks. |

The core is available to build from source. The desktop, adapter, documentation and Homebrew repositories are early-stage projects. Before starting a larger change, open or join an issue in the repository that owns it. A small report with your OS, Poimen revision and steps to reproduce is a good first contribution.
