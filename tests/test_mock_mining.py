"""Exercise the controller against a fake GPU and mock RPC node without hardware."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(os.name == "nt", "POSIX fake executable; Windows CI compiles the real solver")
class MockMiningTest(unittest.TestCase):
    def test_proposal_and_submit(self):
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            (temp / "tests").mkdir()
            for name in ("solo.py", "preflight.py", "template_work.py"):
                shutil.copy2(ROOT / name, temp / name)
            shutil.copy2(ROOT / "tests" / "smoke_solo.py", temp / "tests" / "smoke_solo.py")
            fake = temp / "sa-solver.exe"
            fake.write_text(f'''#!{sys.executable}
import sys
print("SILENTARMY mining mode ready", flush=True)
for line in sys.stdin:
    target, job, header = line.split()
    timestamp = header[200:208]
    print("sol: " + job + " " + timestamp + " " + "00" * 32 + " " + "fd4005" + "00" * 1344, flush=True)
''', encoding="utf-8")
            fake.chmod(0o755)
            result = subprocess.run([sys.executable, str(temp / "tests" / "smoke_solo.py"), "--node-payout"],
                                    cwd=temp, text=True, capture_output=True, timeout=35)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("GPU solo RPC smoke test passed", result.stdout)
