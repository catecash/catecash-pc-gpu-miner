# Codex quick start: Windows GPU miner

## Start with Codex

Open this repository as the Codex workspace and ask Codex to read `AGENTS.md` (if present), `README.md`, and this guide. Tell it your operating system, target network, and whether you want a local preview or a hosted instance. Let it inspect the current branch, available tools, and configuration before it changes anything. Ask it to report the commands it ran and the observed result.

## Credentials

Give Codex **paths and variable names**, never secret values in a prompt. Put API keys, RPC cookies, OAuth credentials, wallet material, and SSH keys in ignored local files or restricted host secret storage. If a service needs a secret, mount a read-only file from outside the Docker build context. Keep server-side secrets out of Git, image layers, build arguments, and container environment variables. Client API keys embedded in browser or mobile builds can be extracted by users; use only keys intended for public clients. Public payout and receiving addresses are configuration, not private keys. Have Codex check tracked and staged files for secrets before any commit or push.

## Install and verify

Use Windows 10/11 with an OpenCL NVIDIA or AMD driver. Follow `README.md`: install MSYS2 UCRT64 build dependencies, run `./build-windows.sh` in UCRT64, then `./build-app.ps1` in PowerShell with Python 3.12.

## Configuration for this repository

The app takes a Zebra RPC cookie file path and a public payout address. Do not give it a wallet private key; keep the cookie restricted to your Windows user.

## Launch and monitor

This is a desktop miner. Start and sync a compatible Catecash Zebra node separately, open `dist\CatecashMiner\CatecashMiner.exe`, select network and RPC, use **Test RPC**, then **Start Mining**. Watch the activity log for accepted blocks or proposal errors.

## Prompt to give Codex

> Build the portable Windows miner, check my OpenCL device, connect to my synced Zebra node using my cookie path, run Test RPC, and show me how to start and monitor mining.

Ask Codex to state the target repository, branch, network, and proposed changes before any push or hosted deployment. For production, have it follow the repository’s release runbook and verify the running instance after the change.
