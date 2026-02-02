"""
Core merge logic: load CSV (from path or file-like), map to schema, merge DataFrames.
"""

import io
import re
from pathlib import Path
from typing import List, Optional, Union

import pandas as pd

from .schema import CSV_TO_TEMPLATE, NUMERIC_COLUMNS, TEMPLATE_HEADERS

ENCODINGS = ("utf-8", "utf-8-sig", "cp1252", "latin-1")


def _read_csv_to_df(source: Union[str, Path, io.BytesIO, bytes]) -> pd.DataFrame:
    """Read CSV from path or bytes into a DataFrame. Tries multiple encodings."""
    if isinstance(source, (str, Path)):
        for enc in ENCODINGS:
            try:
                return pd.read_csv(source, encoding=enc)
            except UnicodeDecodeError:
                continue
        raise UnicodeDecodeError(
            "utf-8", b"", 0, 1,
            "Could not decode CSV with utf-8, utf-8-sig, cp1252, or latin-1",
        )
    # file-like or bytes
    if isinstance(source, bytes):
        raw = source
    else:
        raw = source.getvalue() if hasattr(source, "getvalue") else source.read()
    for enc in ENCODINGS:
        try:
            return pd.read_csv(io.BytesIO(raw), encoding=enc)
        except (UnicodeDecodeError, Exception):
            continue
    raise ValueError("Could not decode CSV. Try saving as UTF-8.")


def _map_to_schema(df: pd.DataFrame, row_limit: Optional[int] = None) -> pd.DataFrame:
    """Map DataFrame columns to TEMPLATE_HEADERS and types."""
    df = df.copy()
    df.columns = df.columns.str.strip()

    out = {}
    for th in TEMPLATE_HEADERS:
        src_col = None
        for c in df.columns:
            if c == th:
                src_col = c
                break
            if CSV_TO_TEMPLATE.get(c) == th:
                src_col = c
                break
        if src_col is not None:
            if th in NUMERIC_COLUMNS:
                out[th] = pd.to_numeric(df[src_col], errors="coerce")
            else:
                out[th] = df[src_col].astype(str).replace("nan", "")
        else:
            out[th] = (
                [""] * len(df) if th not in NUMERIC_COLUMNS else [pd.NA] * len(df)
            )

    result = pd.DataFrame(out, columns=TEMPLATE_HEADERS)
    if row_limit is not None:
        result = result.head(row_limit)
    return result


def load_and_map(
    source: Union[str, Path, io.BytesIO, bytes],
    row_limit: Optional[int] = None,
) -> pd.DataFrame:
    """
    Load one CSV (from file path or file-like/bytes) and return a DataFrame
    with output schema (TEMPLATE_HEADERS).
    """
    df = _read_csv_to_df(source)
    return _map_to_schema(df, row_limit=row_limit)


def merge_dataframes(frames: List[pd.DataFrame]) -> pd.DataFrame:
    """Concatenate DataFrames in order, reset index."""
    if not frames:
        return pd.DataFrame(columns=TEMPLATE_HEADERS)
    return pd.concat(frames, ignore_index=True)


def sort_by_quarter_name(items: List, name_attr: str = "name") -> List:
    """
    Sort items by Q1, Q2, ... in their name (e.g. filename or UploadedFile.name).
    Items can be paths (Path/str) or any object with name_attr (default 'name').
    """
    def q_order(item):
        if isinstance(item, (str, Path)):
            name = Path(item).name
        else:
            name = getattr(item, name_attr, "")
        m = re.search(r"Q(\d+)", name, re.I)
        return int(m.group(1)) if m else 999

    return sorted(items, key=q_order)
