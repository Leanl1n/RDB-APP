"""
Annual Report CSV Merge: Upload CSV files to merge into a single CSV (template schema).
"""

import streamlit as st

from annual_report_csv_merge import (
    TEMPLATE_HEADERS,
    load_and_map,
    merge_dataframes,
    sort_by_quarter_name,
)


def render_upload_section():
    """File uploader and instructions."""
    st.set_page_config(
        page_title="Annual Report CSV Merge",
        layout="centered",
    )
    st.title("Annual Report CSV Merge")
    st.caption(
        "Upload one or more CSV files. They will be merged in order (Q1, Q2, … by filename) "
        "into one CSV with the template schema."
    )
    return st.file_uploader(
        "Choose CSV file(s) to merge (e.g. Q1, Q2, …)",
        type=["csv"],
        accept_multiple_files=True,
        help="Make sure your CSV files are saved in UTF-8 format so that all text (including Chinese and other Unicode characters) displays correctly.",
    )


def load_uploaded_files(uploaded_files):
    """Load and map each uploaded file; return list of DataFrames and ordered file list."""
    ordered = sort_by_quarter_name(uploaded_files)
    frames = []
    for f in ordered:
        try:
            df = load_and_map(f.getvalue() if hasattr(f, "getvalue") else f.read())
            frames.append(df)
        except Exception as e:
            raise ValueError(f"Error reading **{f.name}**: {e}") from e
    return frames, ordered


def render_metrics(merged, num_files):
    """Display file count, row count, column count."""
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Files", num_files)
    with col2:
        st.metric("Total rows", f"{len(merged):,}")
    with col3:
        st.metric("Columns", len(TEMPLATE_HEADERS))


def render_preview(merged, max_rows=500):
    """Expandable preview of merged data."""
    with st.expander("Preview merged data"):
        st.dataframe(merged.head(max_rows), use_container_width=True)


def render_download(merged, filename="Merged_Data.csv"):
    """Download button for merged CSV (UTF-8 with BOM so Excel shows Chinese/Unicode correctly)."""
    csv_str = merged.to_csv(index=False)
    csv_bytes = csv_str.encode("utf-8-sig")  # UTF-8 with BOM
    st.download_button(
        label="Download merged CSV",
        data=csv_bytes,
        file_name=filename,
        mime="text/csv; charset=utf-8",
    )


def main():
    uploaded = render_upload_section()

    if not uploaded:
        st.info("Upload one or more CSV files to get started.")
        return

    with st.spinner("Loading and mapping CSVs..."):
        try:
            frames, ordered = load_uploaded_files(uploaded)
        except ValueError as e:
            st.error(str(e))
            return

    if not frames:
        st.error("No valid data to merge.")
        return

    merged = merge_dataframes(frames)

    st.success(f"Merged **{len(ordered)}** file(s) → **{len(merged):,}** rows.")
    render_metrics(merged, len(ordered))
    render_preview(merged)
    render_download(merged)


if __name__ == "__main__":
    main()
