import sys
sys.stdout.buffer.write(b"O" * (128 * 1024))
sys.stdout.buffer.flush()
sys.stderr.buffer.write(b"E" * (128 * 1024))
sys.stderr.buffer.flush()
