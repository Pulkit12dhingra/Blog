import asyncio
import subprocess
import demo

def test_run_and_popen():
    assert demo.run_once() == ({"count":4,"sum":100},0)
    assert demo.popen_roundtrip() == ({"count":4,"sum":100},0)

def test_nonzero_exit():
    assert demo.fail_report() == {"returncode":7,"stderr":"invalid report","stdout":""}
    try:
        subprocess.run(demo.command("fail"), check=True, capture_output=True)
    except subprocess.CalledProcessError as exc:
        assert exc.returncode == 7
    else:
        raise AssertionError("check must fail")

def test_pipe_collection():
    assert demo.pipe_demo() == {"stdout_bytes":131072,"stderr_bytes":131072,"returncode":0}

def test_async_wait_order():
    sync, async_events = asyncio.run(demo.compare_waits())
    assert sync.index("wait-end") < sync.index("heartbeat")
    assert async_events.index("heartbeat") < async_events.index("wait-end")

def test_async_timeout():
    assert asyncio.run(demo.timeout_case()) == "timeout: child killed and reaped"

def test_async_nonzero():
    try:
        asyncio.run(demo.async_report(mode="fail"))
    except subprocess.CalledProcessError as exc:
        assert exc.returncode == 7
    else:
        raise AssertionError("nonzero must not parse as successful JSON")

def test_timeout_cancel_cleanup():
    async def run():
        task = asyncio.create_task(demo.async_report(mode="slow"))
        await asyncio.sleep(.1)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            return True
    assert asyncio.run(run())
