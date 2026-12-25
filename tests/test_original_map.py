import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import original_map

class TestMap(unittest.TestCase):
    def test_project_corners(self):
        bounds = [0, 0, 10, 10]
        self.assertEqual(original_map.project(0, 0, bounds, (1280, 720)), (70, 650))
        self.assertEqual(original_map.project(10, 10, bounds, (1280, 720)), (1210, 70))
    def test_draw_size(self):
        img = original_map.draw({"title": "T", "bounds": [0, 0, 10, 10],
                                 "places": [{"name": "A", "lon": 5, "lat": 5}]})
        self.assertEqual(img.size, (1280, 720))

if __name__ == "__main__":
    unittest.main()
