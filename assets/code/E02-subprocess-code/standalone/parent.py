import json, subprocess, sys
from pathlib import Path
worker = Path(__file__).with_name("report_worker.py")
data = [10, 20, 30, 40]
result = subprocess.run(
    [sys.executable, str(worker)],
    input=json.dumps(data), text=True,
    capture_output=True,
)
print(result.returncode)
print(result.stdout.strip())
print(result.stderr.strip())
