# file_downloader.py
# -
# Downloads the employee file from Google Drive.
# Retries up to MAX_RETRIES times on failure.
# -

import time
import logging
import requests

from settings import GOOGLE_DRIVE_URL, DOWNLOAD_PATH, MAX_RETRIES, RETRY_DELAY
from alert import notify_failure

logger = logging.getLogger(__name__)


def download_file(
    url: str = GOOGLE_DRIVE_URL,
    dest_path: str = DOWNLOAD_PATH,
    max_retries: int = MAX_RETRIES,
) -> str:
    """
    Download file from URL and save to disk.
    Returns the final file path including extension.
    """
    attempt = 0

    while attempt < max_retries:
        attempt += 1
        logger.info(f"Download attempt {attempt}/{max_retries}")

        try:
            # stream=True avoids loading the whole file into memory
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()  # Error on HTTP 4xx/5xx

            # Detect file type from response headers
            content_type = response.headers.get("Content-Type", "")
            if "csv" in content_type or "text/plain" in content_type:
                ext = ".csv"
            elif "spreadsheetml" in content_type or "excel" in content_type:
                ext = ".xlsx"
            else:
                ext = ".csv"  # Default to CSV if unknown
                logger.warning(f"Unknown content type '{content_type}', assuming CSV")

            final_path = dest_path + ext

            # Write file to disk in small chunks
            with open(final_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            logger.info(f"File downloaded: {final_path}")
            return final_path

        except requests.exceptions.RequestException as exc:
            logger.error(f"Attempt {attempt} failed: {exc}")
            if attempt < max_retries:
                logger.info(f"Retrying in {RETRY_DELAY}s...")
                time.sleep(RETRY_DELAY)
            else:
                msg = f"Download failed after {max_retries} attempts: {exc}"
                notify_failure(msg)
                raise RuntimeError(msg) from exc
