import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import semantic


class IndexTests(unittest.TestCase):
    @patch("semantic.encode", side_effect=lambda codes: [[len(c)] for c in codes])
    def test_refresh(self, encode):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "index.json"
            path = root / "maths.py"
            first = "def one(): return 1"
            second = "def two(): return 2"
            path.write_text(first)
            semantic.build_index(root, target)
            encode.reset_mock()
            path.write_text("\n" + first + "\n" + second)
            semantic.build_index(root, target)
            encode.assert_called_once_with([second])
            rows = json.loads(target.read_text())["records"]
            self.assertEqual(rows[0]["start"], 2)
            encode.reset_mock()
            path.write_text(first.replace("return 1", "return 10"))
            semantic.build_index(root, target)
            encode.assert_called_once_with(["def one(): return 10"])
            with patch.object(semantic, "MODEL", "new-model"):
                semantic.build_index(root, target)
                self.assertEqual(encode.call_count, 2)
            path.unlink()
            semantic.build_index(root, target)
            self.assertEqual(json.loads(target.read_text())["records"], [])
