"""Small executable examples for Python 3.13. Direct trusted child only."""
from pathlib import Path
import asyncio
import json
import subprocess
import sys

WORKER = Path(__file__).with_name("report_worker.py")
DATA = [10, 20, 30, 40]

def command(mode="summary"):
    return [sys.executable, str(WORKER), mode]

def run_once(data=DATA):
    result = subprocess.run(
        command(), input=json.dumps(data),
        capture_output=True, text=True, check=True, timeout=2,
    )
    return json.loads(result.stdout), result.returncode

def popen_roundtrip(data=DATA):
    with subprocess.Popen(
        command(), stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ) as proc:
        out, err = proc.communicate(json.dumps(data).encode(), timeout=2)
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, command(), out, err)
    return json.loads(out), proc.returncode

def fail_report():
    result = subprocess.run(command("fail"), capture_output=True, text=True)
    return {"returncode": result.returncode, "stderr": result.stderr.strip(), "stdout": result.stdout}

def pipe_demo():
    with subprocess.Popen(command("flood"), stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        out, err = proc.communicate(timeout=3)
    return {"stdout_bytes": len(out), "stderr_bytes": len(err), "returncode": proc.returncode}

async def async_report(data=DATA, *, mode="summary", timeout=2):
    proc = await asyncio.create_subprocess_exec(
        *command(mode), stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    io_task = asyncio.create_task(proc.communicate(json.dumps(data).encode()))
    try:
        # Shield the ONE pipe-collection task, not the caller's deadline.
        out, err = await asyncio.wait_for(asyncio.shield(io_task), timeout)
    except (TimeoutError, asyncio.CancelledError):
        if proc.returncode is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
        await io_task  # drain/reap direct trusted child with bounded output
        raise
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, command(mode), out, err)
    return json.loads(out)

async def compare_waits():
    """Observe event order, not a hardware speed benchmark."""
    async def exercise(blocking):
        events = []
        async def heartbeat():
            for _ in range(3):
                await asyncio.sleep(.05)
                events.append("heartbeat")
        task = asyncio.create_task(heartbeat())
        await asyncio.sleep(0)  # heartbeat task starts before child wait
        events.append("wait-start")
        if blocking:
            result = subprocess.run(command("delayed_summary"), input=json.dumps(DATA),
                                    capture_output=True, text=True, check=True, timeout=2)
            assert json.loads(result.stdout) == {"count": 4, "sum": 100}
        else:
            assert await async_report(mode="delayed_summary") == {"count": 4, "sum": 100}
        events.append("wait-end")
        await task
        return events
    return await exercise(True), await exercise(False)

async def timeout_case():
    try:
        await async_report(mode="slow", timeout=.15)
    except TimeoutError:
        return "timeout: child killed and reaped"
    raise AssertionError("expected timeout")
