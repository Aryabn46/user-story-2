# data_validator.py
# -
# Checks the DataFrame has all required columns and warns if any values are missing.
# -

import logging
import pandas as pd

from settings import REQUIRED_COLUMNS
from alert import notify_failure

logger = logging.getLogger(__name__)


def validate_data_structure(df: pd.DataFrame) -> pd.DataFrame:
    """
    Validate the employee DataFrame.
    - Fails if any required column is missing.
    - Warns (but continues) if rows have null values.
    Returns the cleaned DataFrame.
    """
    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Check all required columns exist
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        msg = f"Missing required columns: {missing}"
        logger.error(msg)
        notify_failure(msg)
        raise ValueError(msg)

    logger.info("All required columns present.")

    # Warn about any null/empty values
    null_counts = df[REQUIRED_COLUMNS].isnull().sum()
    cols_with_nulls = null_counts[null_counts > 0]
    if not cols_with_nulls.empty:
        logger.warning(f"Null values found:\n{cols_with_nulls}")
    else:
        logger.info("No missing values found.")

    return df
