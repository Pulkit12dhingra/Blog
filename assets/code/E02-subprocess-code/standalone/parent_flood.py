import subprocess, sys
from pathlib import Path
worker = Path(__file__).with_name("flood_worker.py")
with subprocess.Popen(
    [sys.executable, str(worker)],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
) as proc:
    out, err = proc.communicate(timeout=3)
print(len(out), len(err), proc.returncode)
