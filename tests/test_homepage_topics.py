"""Run the browser-independent JavaScript topic regression tests in the blog gate."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

class HomepageTopicTests(unittest.TestCase):
    def test_catalogue_topic_regressions(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node.js is not installed; run node --test tests/topic_filters.test.js")
        result = subprocess.run(
            [node, "--test", str(ROOT / "tests/topic_filters.test.js")],
            cwd=ROOT, text=True, capture_output=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

if __name__ == "__main__":
    unittest.main()
