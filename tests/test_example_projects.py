import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
PROJECTS = ROOT / "examples" / "projects"
EXPECTED = {"finance-retirement-deadline", "history-canal-shares", "fable-looks-rich"}
FILES = ["README.md", "script.txt", "chapters.txt", "subtitles.srt",
         "seo-pack.md", "pinned-comment.txt", "thumb-a-dark.png",
         "thumb-b-bright.png", "thumb-c-banner.png", "thumb-mobile-check.png"]


class TestExampleProjects(unittest.TestCase):
    def test_three_projects_complete(self):
        self.assertEqual({p.name for p in PROJECTS.iterdir() if p.is_dir()}, EXPECTED)
        for slug in EXPECTED:
            for name in FILES:
                self.assertTrue((PROJECTS / slug / name).is_file(), f"{slug}/{name}")

    def test_subtitles_have_timing(self):
        for slug in EXPECTED:
            text = (PROJECTS / slug / "subtitles.srt").read_text(encoding="utf-8")
            self.assertIn("-->", text)


if __name__ == "__main__":
    unittest.main()
