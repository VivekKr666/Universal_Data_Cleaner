# Universal Data Cleaner

## Run the web application

From the project directory, install the dependencies and start Streamlit:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open the local address printed by Streamlit. Upload a CSV, JSON, Excel, or
table-based PDF file, then choose **Clean data and generate reports**. The app
shows previews and lets you download the cleaned data and each report as CSV.

The web interface accepts uploaded files only. URL and database sources remain
available through the command-line application:

```powershell
python main.py --source path\to\data.csv
```
