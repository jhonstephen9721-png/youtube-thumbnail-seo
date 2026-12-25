import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import chapters

class TestChapters(unittest.TestCase):
    def test_render(self):
        out = chapters.render(chapters.parse("0:00 Hook\n0:45 Why\n2:10 Turn\n"))
        self.assertEqual(out, "00:00 Hook\n00:45 Why\n02:10 Turn\n")
    def test_requires_zero_start(self):
        with self.assertRaises(ValueError):
            chapters.parse("0:10 A\n0:30 B\n1:00 C\n")
    def test_requires_three_and_spacing(self):
        with self.assertRaises(ValueError):
            chapters.parse("0:00 A\n0:05 B\n1:00 C\n")

if __name__ == "__main__":
    unittest.main()
