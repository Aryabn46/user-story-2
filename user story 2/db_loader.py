# db_loader.py
# -
# Loads the validated DataFrame into the database.
# Uses SQLite by default — easy to swap for
# PostgreSQL, BigQuery, Snowflake, etc.
# -

import logging
import sqlite3
import pandas as pd

from settings import DB_PATH, TABLE_NAME
from alert import notify_failure

logger = logging.getLogger(__name__)


def load_to_warehouse(df: pd.DataFrame) -> None:
    """
    Write the employee DataFrame to the database.
    Replaces the table on every run (full reload).
    Change if_exists='append' for incremental loads.
    """
    logger.info(f"Loading {len(df)} rows into '{TABLE_NAME}'...")

    try:
        conn = sqlite3.connect(DB_PATH)
        df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)
        conn.close()
        logger.info("Data loaded successfully.")

    except Exception as exc:
        msg = f"Database load failed: {exc}"
        logger.error(msg)
        notify_failure(msg)
        raise
