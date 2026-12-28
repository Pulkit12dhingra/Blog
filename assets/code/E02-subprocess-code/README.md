# Python subprocess — runnable lesson examples
Python 3.13 (standard library, no dependencies for examples).
1. cd standalone; python parent.py; python parent_invalid.py; python parent_check.py (raises intentionally); python parent_popen.py; python parent_flood.py.
2. cd ../advanced; demo.py and report_worker.py implement asynchronous timeout/direct-child cleanup and compare_waits. Example: python -c 'import asyncio,demo; print(asyncio.run(demo.compare_waits())); print(asyncio.run(demo.timeout_case()))'.
3. Tests: pytest standalone/test_standalone.py advanced/test_demo.py (run from zip root with pytest installed).
The two report_worker.py files differ: advanced supports bounded flood and slow modes; keep directories separate. All examples use trusted, bounded local workers, not a security sandbox. No output or code from third-party systems included.
