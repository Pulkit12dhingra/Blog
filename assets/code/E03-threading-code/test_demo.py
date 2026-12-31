import ast, subprocess, sys, unittest
from pathlib import Path
from vendor import VENDORS, fetch
D = Path(__file__).parent

def run(name):
    return subprocess.check_output([sys.executable,str(D/name)],text=True,timeout=5).splitlines()

class LessonTests(unittest.TestCase):
    def test_serial_pool_parity(self):
        a,b=run("sequential.py"),run("pool.py")
        self.assertEqual(a[:2],b[:2])
        self.assertEqual(ast.literal_eval(a[0]),[(v[0],v[2]) for v in VENDORS])
        self.assertEqual(a[1],"total: 40")
    def test_futures_results(self):
        self.assertCountEqual([ast.literal_eval(x) for x in run("futures.py")],[(v[0],v[2]) for v in VENDORS])
    def test_raw_start_join(self):
        lines=run("raw.py"); self.assertEqual(lines[-1],"both finished")
        self.assertCountEqual([ast.literal_eval(x) for x in lines[:-1]],[("A",12),("B",8)])
    def test_forced_race(self):
        for _ in range(3): self.assertEqual(run("race.py"),["stock: 1"])
    def test_lock(self):
        for _ in range(3): self.assertEqual(run("locked.py"),["stock: 2"])
    def test_async_bridge(self):
        lines=run("async_bridge.py")
        self.assertEqual(lines,["blocking:","vendor: ('A', 12)","heartbeat","thread:","heartbeat","vendor: ('A', 12)"])
if __name__ == "__main__":
    unittest.main()
