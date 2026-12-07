# Developer onboarding: catecash-pc-gpu-miner

## Start here

This repository contains the windows gpu miner. Start with [README](README.md) for the current behavior and operating instructions. Read any local `AGENTS.md`, `CONTRIBUTING.md`, `CODEX.md`, and security guidance before changing code. This workspace contains independent Git repositories; run Git commands inside this repository.

Follow [README](README.md) for Windows, OpenCL drivers, and the build scripts.

## Shared development workflow

Follow the [Catecash development workflow](https://github.com/catecash/.github/blob/main/docs/DEVELOPMENT_WORKFLOW.md) for project item selection, solution and step planning, parallel work, verification, pushes, and status updates. Apply the repository-specific checks and release instructions below.

## Local verification

Run the verification commands in [README](README.md) on a Windows host with a supported GPU; document the driver and device tested.

## Naming conventions

Use `snake_case` for Python modules, functions, variables, and test files; `PascalCase` for classes; and `UPPER_SNAKE_CASE` for constants. Follow PEP 8 and any existing formatter. Name tests for the behavior they protect.

## Review and release

Use a local node or devnet to test template, proposal, and submission paths. Keep wallet keys outside the miner.
