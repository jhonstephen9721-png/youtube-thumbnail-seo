import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import pinned_comment

class TestPinnedComment(unittest.TestCase):
    def test_history_questions(self):
        out = pinned_comment.generate("the 1875 Suez shares", "history")
        self.assertIn("the 1875 Suez shares", out)
        self.assertIn("1.", out)
    def test_no_engagement_begging(self):
        out = pinned_comment.generate("retirement deadlines", "finance").lower()
        self.assertNotIn("subscribe", out)
        self.assertNotIn("like this video", out)
    def test_topic_required(self):
        with self.assertRaises(ValueError):
            pinned_comment.generate("  ")

if __name__ == "__main__":
    unittest.main()
