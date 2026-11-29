# Catecash PC GPU Miner

[Get started with Codex](CODEX.md): installation, credentials, launch, and monitoring.

Windows desktop solo miner for Catecash Zebra, with a GUI for NVIDIA and AMD GPUs. The solver uses the vendor's OpenCL driver, including NVIDIA GPUs that also support CUDA. It is based on the Catecash macOS GPU miner and Marc Bevand's SILENTARMY Equihash (200,9) solver. See `LICENSE.upstream` for the solver license.

The app obtains templates through `getblocktemplate`, verifies candidate hashes, asks the node to check block proposals, and submits accepted candidates through `submitblock`. It supports Catecash devnet, testnet, and mainnet. Mining uses the transparent P2PKH address configured on your Catecash Zebra node by default. An optional payout override rewrites the coinbase payout when `catecash-template-helper.exe` is available; keep your wallet's private key outside the miner.

## Requirements

- Windows 10 or 11, 64-bit, with a current NVIDIA or AMD graphics driver that supplies OpenCL.
- A compatible, synchronized Catecash Zebra node exposing `getblockchaininfo`, `getblocktemplate`, and `submitblock` RPCs.
- About 1 GB of free GPU memory for the two Equihash hash tables, plus memory used by the driver and display.
- A local RPC cookie file if the node uses cookie authentication. HTTP is permitted only for loopback; use HTTPS for a remote node.

The GPU duty cycle control sets average active time from 10% to 100%. A single GPU burst can still use the whole device.

## Build on Windows

Install [MSYS2](https://www.msys2.org/) and open its **UCRT64** shell:

```bash
pacman -Syu
pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-python mingw-w64-ucrt-x86_64-opencl-headers mingw-w64-ucrt-x86_64-opencl-icd
./build-windows.sh
```

`build-windows.sh` compiles `sa-solver.exe` and lists detected GPUs. If the UCRT64 shell asks to restart after updating packages, restart it before installing the packages.

Install [Python 3.12](https://www.python.org/downloads/windows/) with the `py` launcher, then use PowerShell in this repository:

```powershell
.\build-app.ps1
```

The portable app is `dist\CatecashMiner\CatecashMiner.exe`. Keep the entire `CatecashMiner` directory together when moving it to another PC. The build includes Python and the solver; no Python installation is required on the destination PC. The graphics driver and a compatible node are still required.

To use a payout override, supply a compatible Windows `catecash-template-helper.exe` beside `build-app.ps1` before packaging, or beside `CatecashMiner.exe` afterward. The optional helper is copied into the portable app when present. Without it, leave the override blank and configure the payout on the node.

The [Windows build workflow](.github/workflows/windows.yml) compiles the solver, runs controller tests, packages the app, and uploads a ZIP artifact for each run. It does not publish a signed release.

## Use

1. Set `mining.miner_address` on the Catecash Zebra node to a transparent P2PKH address you control, unless you will use a payout override with the helper.
2. Start and synchronize the node.
3. Run `CatecashMiner.exe`. Select the network, node RPC URL, and RPC cookie file. Optionally enter a transparent P2PKH payout override for the selected network.
4. Click **Refresh GPUs**, choose the GPU, then **Test RPC**.
5. Click **Start Mining**. The activity log shows the newest work and accepted blocks first. Turn off **Keep latest in view** to scroll through older activity without new messages moving the view. **Stop** terminates the mining process tree.

**Save Settings** stores the RPC URL, RPC cookie **path**, payout override, network, GPU choice, duty cycle, and activity view preference under `%APPDATA%\CatecashMiner\settings.json`. Starting a check or mining, and closing the app, also save these settings. The app does not save cookie contents or wallet keys. Keep the cookie file restricted to the Windows user running the app.

## Verification status

The Python controller and block serialization tests run on the development Mac. The Windows CI job checks that the C solver compiles and the GUI packages on a Windows runner. No NVIDIA or AMD hardware is available here, so actual OpenCL kernel execution, hash rate, and a Windows mined block still require testing on those GPUs. The app reports OpenCL build failures and node proposal rejections in its activity log.
