
import pandas as pd
import pdfplumber
import requests
from io import StringIO
from pathlib import Path
from sqlalchemy import create_engine
from urllib.parse import urlparse


def _load_table_file(file_source, extension):
    if extension == ".csv":
        return pd.read_csv(file_source)

    if extension == ".json":
        return pd.read_json(file_source)

    if extension in [".xlsx", ".xlsm", ".xls"]:
        return pd.read_excel(file_source)

    if extension == ".pdf":
        return _load_pdf(file_source)

    raise ValueError(f"Unsupported file format: {extension}")


def _load_pdf(file_source):
    extracted_tables = []

    with pdfplumber.open(file_source) as pdf:

        for page_number, page in enumerate(pdf.pages, start=1):

            tables = page.extract_tables()

            for table in tables:

                if len(table) > 1:
                    headers = table[0]

                    df = pd.DataFrame(
                        table[1:],
                        columns=headers
                    )

                    df["source_page"] = page_number
                    extracted_tables.append(df)

    if not extracted_tables:
        raise ValueError(
            "No extractable tables found in PDF. "
            "Scanned PDFs may require OCR."
        )

    return pd.concat(
        extracted_tables,
        ignore_index=True
    )


def load_uploaded_file(uploaded_file):
    filename = getattr(uploaded_file, "name", "")

    if not filename:
        raise ValueError("The uploaded file must have a filename.")

    extension = Path(filename).suffix.lower()
    uploaded_file.seek(0)

    return _load_table_file(uploaded_file, extension)


def load_source(source, query=None):

    # 1. Load data from a database
    if query:
        engine = create_engine(source)

        with engine.connect() as connection:
            return pd.read_sql(query, connection)

    # 2. Load data from a website
    if source.startswith(("http://", "https://")):

        response = requests.get(source, timeout=30)
        response.raise_for_status()

        content = response.text
        path = urlparse(source).path.lower()

        if path.endswith(".csv"):
            return pd.read_csv(StringIO(content))

        elif path.endswith(".json"):
            return pd.read_json(StringIO(content))

        elif path.endswith((".xlsx", ".xls")):
            return pd.read_excel(source)

        else:
            tables = pd.read_html(StringIO(content))

            if not tables:
                raise ValueError("No HTML tables found.")

            return tables[0]

    # 3. Load local files
    file_path = Path(source)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {source}")

    extension = file_path.suffix.lower()

    return _load_table_file(file_path, extension)
