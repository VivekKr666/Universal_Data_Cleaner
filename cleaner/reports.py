
import json
from pathlib import Path


def save_reports(
    cleaned_data,
    missing_report,
    duplicates,
    outliers,
    output_folder
):

    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    # Save cleaned dataset
    cleaned_data.to_csv(
        output_folder / "cleaned_data.csv",
        index=False
    )

    # Save missing values separately
    missing_report.to_csv(
        output_folder / "missing_values.csv",
        index=False
    )

    # Save duplicate records
    duplicates.to_csv(
        output_folder / "duplicates.csv",
        index=False
    )

    # Save detected outliers
    outliers.to_csv(
        output_folder / "outliers.csv",
        index=False
    )

    # Create summary report
    summary = {
        "total_cleaned_records": int(len(cleaned_data)),
        "missing_values_found": int(len(missing_report)),
        "duplicate_records_found": int(len(duplicates)),
        "outliers_detected": int(len(outliers)),
        "columns": list(cleaned_data.columns),
        "data_types": {
            column: str(dtype)
            for column, dtype in cleaned_data.dtypes.items()
        }
    }

    with open(
        output_folder / "cleaning_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(summary, file, indent=4, default=str)

    print("\nAll reports generated successfully!")
