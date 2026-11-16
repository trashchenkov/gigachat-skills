"""Offline regressions for verification helpers; no credentials or network required."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
import common


class UploadResultTests(unittest.TestCase):
    def check_response(self, response):
        class Client:
            handle = None

            def upload_file(self, file):
                self.handle = file
                return response

        with tempfile.NamedTemporaryFile() as file:
            client = Client()
            try:
                return common.upload_file_best_effort(client, Path(file.name))
            finally:
                self.assertTrue(
                    client.handle.closed, "upload handle must close on every outcome"
                )

    def test_rejects_absent_and_empty_ids(self):
        for response in [
            None,
            object(),
            SimpleNamespace(id_=""),
            SimpleNamespace(id_=None),
        ]:
            with (
                self.subTest(response=type(response).__name__),
                self.assertRaises(ValueError),
            ):
                self.check_response(response)

    def test_accepts_nonempty_file_id(self):
        self.assertEqual(
            self.check_response(SimpleNamespace(id_="file-123")), "file-123"
        )


class ResponseTextTests(unittest.TestCase):
    def test_unrecognized_object_does_not_pass_as_text(self):
        with self.assertRaises(ValueError):
            common.text_from_native_response(
                SimpleNamespace(unexpected="nonempty repr")
            )

    def test_extracts_both_contracts(self):
        v1 = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="hello"))]
        )
        v2 = SimpleNamespace(
            messages=[SimpleNamespace(content=[SimpleNamespace(text="hello")])]
        )
        self.assertEqual(common.text_from_native_response(v1), "hello")
        self.assertEqual(common.text_from_native_response(v2), "hello")


if __name__ == "__main__":
    unittest.main()
