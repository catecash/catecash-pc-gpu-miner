"""Preprocess the OpenCL source into a portable C string literal."""

import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
compiler = sys.argv[1] if len(sys.argv) > 1 else "gcc"
source = root / "solver" / "input.cl"
result = subprocess.run([compiler, "-E", "-P", "-x", "c", str(source)],
                        check=True, capture_output=True, text=True)
lines = result.stdout.splitlines(keepends=True)
(root / "solver" / "_kernel.h").write_text(
    "static const char *ocl_code =\n" + "\n".join(json.dumps(line) for line in lines) + ";\n",
    encoding="utf-8")
