# file_parser.py
# -
# Detects the file type and loads it into a pandas DataFrame for further processing.
# -

import logging
import pandas as pd
from pathlib import Path

from alert import notify_failure

logger = logging.getLogger(__name__)


def detect_file_type(file_path: str) -> str:
    """
    Check the file extension and return 'csv' or 'excel'.
    Raises ValueError for unsupported types.
    """
    ext = Path(file_path).suffix.lower()
    logger.info(f"File extension detected: {ext}")

    if ext == ".csv":
        return "csv"
    elif ext in (".xlsx", ".xls"):
        return "excel"
    else:
        msg = f"Unsupported file type: {ext}"
        logger.error(msg)
        notify_failure(msg)
        raise ValueError(msg)


def parse_file(file_path: str, file_type: str) -> pd.DataFrame:
    """
    Read the file into a pandas DataFrame.
    file_type must be 'csv' or 'excel'.
    """
    logger.info(f"Parsing file: {file_path} as {file_type}")

    try:
        if file_type == "csv":
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path, engine="openpyxl")

        logger.info(f"Parsed {len(df)} rows, {len(df.columns)} columns")
        logger.info(f"Columns: {list(df.columns)}")
        return df

    except Exception as exc:
        msg = f"Failed to parse file: {exc}"
        logger.error(msg)
        notify_failure(msg)
        raise
