import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import api
from fastapi import HTTPException


class ProjectTests(unittest.TestCase):
    @patch("semantic.encode", side_effect=lambda texts: [[1.] for _ in texts])
    @patch("ask.generate", return_value="Example")
    def test_isolation_refresh_and_unknown_id(self, generate, encode):
        with tempfile.TemporaryDirectory() as tmp, patch.object(api, "STORE", Path(tmp)):
            def folder(name):
                return api.Folder(name="same", files={"src/main.py": f"def {name}(): return 1"})

            a = api.import_folder(folder("one"))["id"]
            b = api.import_folder(folder("two"))["id"]
            self.assertNotEqual(a, b)
            self.assertEqual(len(api.projects()), 3)
            api.import_folder(folder("updated"), a)
            for key, name in [(a, "updated"), (b, "two")]:
                self.assertEqual(api.stats(key)["total_functions"], 1)
                result = api.ask(api.Question(question="example"), key)
                self.assertEqual(result["source"]["name"], name)
            with self.assertRaises(HTTPException):
                api.stats("../sample")
            with self.assertRaises(HTTPException):
                api.import_folder(api.Folder(name="same", files={"a.py": "pass"}), a)
            self.assertEqual(api.stats(a)["total_functions"], 1)
