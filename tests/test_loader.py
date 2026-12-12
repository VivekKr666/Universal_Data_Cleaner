import unittest
from io import BytesIO

import pandas as pd

from cleaner.loader import load_uploaded_file


class LoadUploadedFileTests(unittest.TestCase):
    def test_loads_csv_upload(self):
        uploaded_file = BytesIO(b"name,age\nAda,36\n")
        uploaded_file.name = "people.csv"

        data = load_uploaded_file(uploaded_file)

        self.assertEqual(data.to_dict(orient="records"), [
            {"name": "Ada", "age": 36}
        ])

    def test_rejects_unsupported_upload_type(self):
        uploaded_file = BytesIO(b"data")
        uploaded_file.name = "notes.txt"

        with self.assertRaisesRegex(ValueError, "Unsupported file format"):
            load_uploaded_file(uploaded_file)


if __name__ == "__main__":
    unittest.main()
