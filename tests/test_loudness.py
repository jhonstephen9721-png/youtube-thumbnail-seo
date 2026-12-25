import math, struct, sys, tempfile, unittest, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import loudness

class TestLoudness(unittest.TestCase):
    def test_sine_wave(self):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            path = f.name
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
            frames = b"".join(struct.pack("<h", int(16384 * math.sin(2 * math.pi * 440 * i / 8000)))
                               for i in range(8000))
            w.writeframes(frames)
        stats = loudness.analyze(path)
        self.assertAlmostEqual(stats["duration_seconds"], 1.0, places=2)
        self.assertAlmostEqual(stats["peak_dbfs"], -6.0, delta=0.2)
        self.assertIn("Peak:", loudness.report(stats))

if __name__ == "__main__":
    unittest.main()
