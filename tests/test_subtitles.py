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
    def test_cjk_wraps_by_character(self):
        line = "英国没有入侵埃及是为了土地而是为了保护一笔股票交易这才是真相"
        lines = subtitles.wrap_caption(line)
        self.assertGreater(len(lines), 1)
        self.assertTrue(all(len(x) <= 21 for x in lines))
        self.assertEqual("".join(lines), line)
    def test_cjk_closing_punctuation_never_starts_a_line(self):
        line = "英国没有入侵埃及是为了土地而是为了保护一笔股票交易。"
        lines = subtitles.wrap_caption(line, lang="zh")
        self.assertFalse(any(x[0] in subtitles.NO_LINE_START for x in lines))
    def test_detects_scripts(self):
        self.assertEqual(subtitles.detect_lang("これはテストです"), "ja")
        self.assertEqual(subtitles.detect_lang("یہ ایک مثال ہے"), "ur")
        self.assertEqual(subtitles.detect_lang("Hello world"), "en")
    def test_language_width_and_override(self):
        urdu = "یہ نہر مصر کی نہیں تھی یہ ایک کمپنی کی تھی اور یہی اصل کہانی ہے"
        self.assertTrue(all(len(x) <= 36 for x in subtitles.wrap_caption(urdu)))
        self.assertTrue(all(len(x) <= 10 for x in
                            subtitles.wrap_caption("one two three four five", width=10)))
    def test_rejects_bad_duration(self):
        with self.assertRaises(ValueError):
            subtitles.parse("0 | Nope")

if __name__ == "__main__":
    unittest.main()
