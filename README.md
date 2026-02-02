# Annual Report CSV Merge

Upload one or more CSV files (e.g. Q1, Q2, Q3, Q4) and merge them into a single CSV using the Annual Report template schema.

## Run the app

From the project root:

```bash
pip install -r requirements.txt
python run.py
```

Or:

```bash
streamlit run src/app.py
```

## CSV format

- **Encoding:** Make sure your CSV files are saved in **UTF-8** format so that all text (including Chinese and other Unicode characters) is handled correctly. If you see garbled text after merging, re-save the source CSVs as UTF-8 and upload again.
- Files are merged in quarter order when filenames contain Q1, Q2, etc.
- The merged output is UTF-8 with BOM so it opens correctly in Excel.

## Project structure

```
src/
  app.py                    # Streamlit UI
  annual_report_csv_merge/  # Merge logic and schema
run.py                      # Run app from root
requirements.txt
```
