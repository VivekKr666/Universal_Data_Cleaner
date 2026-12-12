import hashlib

import pandas as pd
import streamlit as st

from cleaner.cleaning import clean_data
from cleaner.loader import load_uploaded_file


st.set_page_config(
    page_title="Universal Data Cleaner",
    layout="wide"
)

st.title("Universal Data Cleaner")
st.write(
    "Upload a data file to standardize text, identify missing values, "
    "remove duplicate rows, detect data types, and report outliers."
)

uploaded_file = st.file_uploader(
    "Choose a data file",
    type=["csv", "json", "xlsx", "xlsm", "xls", "pdf"]
)

if uploaded_file is None:
    st.info("Supported formats: CSV, JSON, Excel, and PDFs with extractable tables.")
    st.stop()

upload_content = uploaded_file.getvalue()
upload_signature = hashlib.sha256(
    uploaded_file.name.encode("utf-8") + b"\0" + upload_content
).hexdigest()

if st.session_state.get("upload_signature") != upload_signature:
    st.session_state["upload_signature"] = upload_signature
    st.session_state.pop("cleaning_result", None)

try:
    raw_data = load_uploaded_file(uploaded_file)
except (ValueError, UnicodeDecodeError, OSError, pd.errors.ParserError) as error:
    st.error(f"Could not read the uploaded file: {error}")
    st.stop()

st.subheader("Source data")
st.caption(f"{len(raw_data):,} rows · {len(raw_data.columns):,} columns")
st.dataframe(raw_data.head(100), use_container_width=True)

if st.button("Clean data and generate reports", type="primary"):
    try:
        st.session_state["cleaning_result"] = clean_data(raw_data)
    except ValueError as error:
        st.error(f"Could not clean this dataset: {error}")

result = st.session_state.get("cleaning_result")

if result is not None:
    cleaned_data, missing_report, duplicates, outliers = result

    st.subheader("Cleaning summary")
    metric_columns = st.columns(4)
    metric_columns[0].metric("Rows after cleaning", f"{len(cleaned_data):,}")
    metric_columns[1].metric("Missing values", f"{len(missing_report):,}")
    metric_columns[2].metric("Duplicate records", f"{len(duplicates):,}")
    metric_columns[3].metric("Outliers detected", f"{len(outliers):,}")

    result_tabs = st.tabs([
        "Cleaned data",
        "Missing values",
        "Duplicates",
        "Outliers"
    ])
    report_tables = [
        ("cleaned_data.csv", cleaned_data),
        ("missing_values.csv", missing_report),
        ("duplicates.csv", duplicates),
        ("outliers.csv", outliers)
    ]

    for tab, (filename, report_data) in zip(result_tabs, report_tables):
        with tab:
            st.caption(f"{len(report_data):,} rows")
            st.dataframe(report_data.head(500), use_container_width=True)
            st.download_button(
                f"Download {filename}",
                data=report_data.to_csv(index=False).encode("utf-8-sig"),
                file_name=filename,
                mime="text/csv",
                key=f"download_{filename}"
            )
