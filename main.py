
import argparse

from cleaner.loader import load_source
from cleaner.cleaning import clean_data
from cleaner.reports import save_reports


def main():

    parser = argparse.ArgumentParser(
        description="Universal Automated Data Cleaner"
    )

    parser.add_argument(
        "--source",
        required=True,
        help="Local file, website URL or database connection URL"
    )

    parser.add_argument(
        "--query",
        help="SQL query for database sources"
    )

    parser.add_argument(
        "--output",
        default="data/output",
        help="Output folder"
    )

    args = parser.parse_args()

    try:

        print("\nLoading data...")

        raw_data = load_source(
            args.source,
            query=args.query
        )

        print("\nOriginal dataset shape:")
        print(raw_data.shape)

        print("\nStarting automatic cleaning...")

        (
            cleaned_data,
            missing_report,
            duplicates,
            outliers
        ) = clean_data(raw_data)

        print("\nSaving reports...")

        save_reports(
            cleaned_data,
            missing_report,
            duplicates,
            outliers,
            args.output
        )

        print("\n========== CLEANING SUMMARY ==========")

        print("Original rows:", len(raw_data))
        print("Cleaned rows:", len(cleaned_data))
        print("Missing values:", len(missing_report))
        print("Duplicate records:", len(duplicates))
        print("Outliers:", len(outliers))

        print("\nCleaning completed successfully!")

    except Exception as error:

        print("\nERROR:", error)


if __name__ == "__main__":
    main()
