# Developer best practices: catecash-pc-gpu-miner

Read [Catecash developer best practices](https://github.com/catecash/.github/blob/main/docs/DEVELOPER_BEST_PRACTICES.md) first. Ask the coding agent for the full task list, review and split vague tasks into atomic leaves, and execute the approved dependency tree. For any build or test, instruct the agent to start it without active monitoring. The developer will prompt a result check; that check reports only passed, failed, or still running and triggers no follow-up action.

## Project checks

Run the verification commands in [README](README.md) on a Windows host with a supported GPU; document the driver and device tested.

## Review and release

Use a local node or devnet to test template, proposal, and submission paths. Keep wallet keys outside the miner.

## Naming

Use `snake_case` for Python modules, functions, variables, and test files; `PascalCase` for classes; and `UPPER_SNAKE_CASE` for constants. Follow PEP 8 and any existing formatter. Name tests for the behavior they protect.

Use the shared [repository naming conventions](https://github.com/catecash/.github/blob/main/docs/REPOSITORY_NAMING.md). The shared naming document will be expanded as new conventions are defined. Read local `AGENTS.md` and `CONTRIBUTING.md` when present before editing.
