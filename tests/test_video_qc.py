import importlib.util, pathlib, unittest

spec = importlib.util.spec_from_file_location(
    "video_qc",
    pathlib.Path(__file__).parent.parent / "scripts" / "video_qc.py")
video_qc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(video_qc)


def stats(**overrides):
    base = {"duration_seconds": 60.0, "size_bytes": 10_000_000,
            "width": 1280, "height": 720, "video_codec": "h264",
            "audio_codec": "aac", "loudness_lufs": -14.8,
            "true_peak_db": -1.1, "silent_gaps": []}
    base.update(overrides)
    return base


class TestVideoQc(unittest.TestCase):
    def test_clean_video_passes(self):
        failures, warnings = video_qc.evaluate(stats())
        self.assertEqual(failures, [])
        self.assertEqual(warnings, [])

    def test_peak_above_limit_fails(self):
        failures, _ = video_qc.evaluate(stats(true_peak_db=0.2))
        self.assertEqual(len(failures), 1)
        self.assertIn("clip", failures[0])

    def test_quiet_and_silent_gaps_warn(self):
        failures, warnings = video_qc.evaluate(stats(
            loudness_lufs=-16.7, silent_gaps=[(5.0, 10.4), (20.0, 22.5)]))
        # -16.7 LUFS is above the quiet threshold; gaps still warn.
        self.assertEqual(failures, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("longest 5.4s", warnings[0])
        _, warnings = video_qc.evaluate(stats(loudness_lufs=-19.0))
        self.assertIn("quiet", warnings[0])

    def test_missing_audio_fails(self):
        failures, _ = video_qc.evaluate(stats(audio_codec=None))
        self.assertIn("no audio stream", failures)

    def test_parse_loudnorm_and_silences(self):
        stderr = ('[Parsed_loudnorm_0] \n{\n"input_i" : "-14.80",\n'
                  '"input_tp" : "-1.10"\n}\n')
        self.assertEqual(video_qc.parse_loudnorm(stderr), (-14.8, -1.1))
        self.assertEqual(video_qc.parse_loudnorm("no stats"), (None, None))
        log = ("silence_start: 5.0\nsilence_end: 10.4 | silence_duration: 5.4\n"
               "silence_start: 20.0\nsilence_end: 21.0 | silence_duration: 1.0\n")
        self.assertEqual(video_qc.parse_silences(log), [(5.0, 10.4)])


if __name__ == "__main__":
    unittest.main()
