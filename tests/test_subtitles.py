import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import subtitles

class TestSubtitles(unittest.TestCase):
    def test_parse_durations(self):
        caps = subtitles.parse("2 | Hello\nWorld\n", default_seconds=3)
        self.assertEqual(caps, [(0.0, 2.0, "Hello"), (2.0, 5.0, "World")])
    def test_srt_and_vtt(self):
        caps = subtitles.parse("1.5 | Hello world")
        self.assertIn("00:00:00,000 --> 00:00:01,500", subtitles.render(caps, "srt"))
        self.assertTrue(subtitles.render(caps, "vtt").startswith("WEBVTT"))
    def test_rejects_bad_duration(self):
        with self.assertRaises(ValueError):
            subtitles.parse("0 | Nope")

if __name__ == "__main__":
    unittest.main()
