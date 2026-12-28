import json, subprocess, sys
from pathlib import Path
worker = Path(__file__).with_name("report_worker.py")
data = [10, 20, 30, 40]
with subprocess.Popen(
    [sys.executable, str(worker)],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
) as proc:
    payload = json.dumps(data).encode()
    out, err = proc.communicate(payload)
    if proc.returncode != 0:
        raise RuntimeError(err.decode())
print(proc.returncode)
print(json.loads(out))
