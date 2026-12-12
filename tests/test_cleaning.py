import unittest

import pandas as pd

from cleaner.cleaning import clean_data


class CleanDataTests(unittest.TestCase):
    def test_rejects_column_names_that_collide_after_normalization(self):
        data = pd.DataFrame(
            [["Ada", "Lovelace"]],
            columns=["First Name", "first_name"]
        )

        with self.assertRaisesRegex(
            ValueError,
            "duplicated after normalization"
        ):
            clean_data(data)

    def test_reports_values_that_fail_numeric_conversion(self):
        data = pd.DataFrame({
            "amount": ["1", "2", "3", "invalid", "4"]
        })

        cleaned, missing_report, _, _ = clean_data(data)

        self.assertTrue(pd.isna(cleaned.loc[3, "amount"]))
        self.assertEqual(len(missing_report), 1)
        self.assertEqual(
            missing_report.iloc[0].to_dict(),
            {
                "row_index": 3,
                "column": "amount",
                "missing_value": "invalid"
            }
        )

    def test_reports_values_that_fail_date_conversion(self):
        data = pd.DataFrame({
            "event_date": [
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
                "invalid",
                "2024-01-05"
            ]
        })

        cleaned, missing_report, _, _ = clean_data(data)

        self.assertTrue(pd.isna(cleaned.loc[3, "event_date"]))
        self.assertEqual(len(missing_report), 1)
        self.assertEqual(missing_report.iloc[0]["missing_value"], "invalid")

    def test_preserves_original_name_capitalization(self):
        data = pd.DataFrame({
            "name": ["IBM", "McDonald"]
        })

        cleaned, _, _, _ = clean_data(data)

        self.assertEqual(cleaned["name"].tolist(), ["IBM", "McDonald"])


if __name__ == "__main__":
    unittest.main()
