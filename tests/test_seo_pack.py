import subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).parents[1]

class TestSeoPack(unittest.TestCase):
    def test_cli_writes_pack(self):
        out = ROOT / "examples" / "_test-pack.md"
        subprocess.run([sys.executable, str(ROOT / "scripts" / "seo_pack.py"),
                        "--topic", "suez canal shares", "--category", "history",
                        "--keyword", "Suez Canal", "--out", str(out)], check=True)
        text = out.read_text(encoding="utf-8")
        out.unlink()
        self.assertIn("Suez", text)

if __name__ == "__main__":
    unittest.main()
