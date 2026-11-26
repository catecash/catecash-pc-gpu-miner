#!/usr/bin/env bash
set -euo pipefail
if [[ "${MSYSTEM:-}" != UCRT64 ]]; then
  echo 'Run in the MSYS2 UCRT64 shell.' >&2
  exit 1
fi
cd "$(dirname "$0")"
python build-kernel.py gcc
gcc -O2 -std=gnu11 -Wno-deprecated-declarations -DCL_USE_DEPRECATED_OPENCL_1_2_APIS \
  -o sa-solver.exe solver/main.c solver/blake.c solver/sha256.c \
  -lOpenCL -lbcrypt
if ! ./sa-solver.exe --list; then
  echo 'Solver built, but no OpenCL GPU was detected on this machine.' >&2
fi
