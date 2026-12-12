
import pandas as pd


def clean_data(df):

    df = df.copy()

    # ==================================
    # 1. CLEAN COLUMN NAMES
    # ==================================

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    duplicate_columns = df.columns[
        df.columns.duplicated(keep=False)
    ].unique()

    if len(duplicate_columns):
        names = ", ".join(map(str, duplicate_columns))
        raise ValueError(
            f"Column names are duplicated after normalization: {names}"
        )

    # ==================================
    # 2. STANDARDIZE TEXT
    # ==================================

    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

        # Standardize common missing-value labels
        missing_labels = [
            "", "na", "n/a", "null", "none",
            "nan", "not available"
        ]

        df[column] = df[column].mask(
            df[column].str.lower().isin(missing_labels)
        )

        # Standardize email addresses
        if "email" in column:

            df[column] = df[column].str.lower()

    # ==================================
    # 3. IDENTIFY MISSING VALUES
    # ==================================

    missing_values = []

    for column in df.columns:

        missing_rows = df[df[column].isna()]

        for index in missing_rows.index:

            missing_values.append({
                "row_index": index,
                "column": column,
                "missing_value": "NULL"
            })

    # ==================================
    # 4. FIND DUPLICATES
    # ==================================

    duplicates = df[df.duplicated(keep=False)].copy()

    df = df.drop_duplicates().copy()

    # ==================================
    # 5. AUTOMATIC DATA TYPE DETECTION
    # ==================================

    protected_words = [
        "id", "code", "phone", "mobile",
        "postal", "zip", "account"
    ]

    for column in df.columns:

        if any(word in column for word in protected_words):
            continue

        if not (
            pd.api.types.is_object_dtype(df[column])
            or pd.api.types.is_string_dtype(df[column])
        ):
            continue

        values = df[column].dropna()

        if len(values) == 0:
            continue

        # Detect date-like columns
        if any(word in column for word in [
            "date", "time", "created", "updated"
        ]):

            original_values = df[column].copy()
            converted = pd.to_datetime(
                original_values,
                errors="coerce",
                format="mixed"
            )

            if converted.notna().sum() / len(values) >= 0.8:
                invalid_mask = original_values.notna() & converted.isna()
                for index, value in original_values[invalid_mask].items():
                    missing_values.append({
                        "row_index": index,
                        "column": column,
                        "missing_value": value
                    })

                df[column] = converted

                continue

        # Detect numeric columns
        original_values = df[column].copy()
        converted = pd.to_numeric(
            original_values,
            errors="coerce"
        )

        if converted.notna().sum() / len(values) >= 0.8:
            invalid_mask = original_values.notna() & converted.isna()
            for index, value in original_values[invalid_mask].items():
                missing_values.append({
                    "row_index": index,
                    "column": column,
                    "missing_value": value
                })

            df[column] = converted

    # ==================================
    # 6. DETECT OUTLIERS USING IQR
    # ==================================

    outlier_records = []

    excluded_columns = [
        "id", "code", "phone", "mobile",
        "postal", "zip", "account"
    ]

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        if any(word in column for word in excluded_columns):
            continue

        values = df[column].dropna()

        if len(values) < 4:
            continue

        Q1 = values.quantile(0.25)
        Q3 = values.quantile(0.75)

        IQR = Q3 - Q1

        lower_limit = Q1 - 1.5 * IQR
        upper_limit = Q3 + 1.5 * IQR

        mask = (
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        )

        for index in df[mask].index:

            outlier_records.append({
                "row_index": index,
                "column": column,
                "value": df.loc[index, column],
                "lower_limit": lower_limit,
                "upper_limit": upper_limit
            })

    outlier_report = pd.DataFrame(
        outlier_records,
        columns=[
            "row_index",
            "column",
            "value",
            "lower_limit",
            "upper_limit"
        ]
    )

    missing_report = pd.DataFrame(
        missing_values,
        columns=[
            "row_index",
            "column",
            "missing_value"
        ]
    )

    return (
        df,
        missing_report,
        duplicates,
        outlier_report
    )
