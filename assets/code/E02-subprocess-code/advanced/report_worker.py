"""Trusted, bounded demo worker for the E02 lesson. Never executes user code."""
import json
import sys
import time

mode = sys.argv[1] if len(sys.argv) > 1 else "summary"
if mode == "fail":
    print("invalid report", file=sys.stderr, flush=True)
    sys.exit(7)
if mode == "slow":
    time.sleep(3)  # intentionally bounded, terminated by demo parent
    print('{"late": true}', flush=True)
    sys.exit(0)
if mode == "flood":
    # Bounded output, no deliberately deadlocked process.
    sys.stdout.buffer.write(b"O" * (128 * 1024))
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(b"E" * (128 * 1024))
    sys.stderr.buffer.flush()
    sys.exit(0)
data = json.load(sys.stdin)
if mode == "delayed_summary":
    time.sleep(.25)
if not isinstance(data, list) or not all(type(x) is int for x in data):
    print("invalid report", file=sys.stderr, flush=True)
    sys.exit(7)
print(json.dumps({"count": len(data), "sum": sum(data)}), flush=True)
