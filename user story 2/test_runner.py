# test_runner.py
# -
# All 5 acceptance-criteria test cases.
# Run with:  python main.py --test
# -

import os
import logging
import tempfile
import pandas as pd

from file_downloader import download_file
from file_parser import detect_file_type, parse_file
from data_validator import validate_data_structure

logger = logging.getLogger(__name__)

GDRIVE_URL = (
    "https://drive.google.com/uc"
    "?id=1AWPf-pJodJKeHsARQK_RHiNsE8fjPCVK&export=download"
)

# Download the real file ONCE and reuse across all test cases 
def get_real_file():
    """
    Downloads the actual employee file from Google Drive.
    Saves to a temp path and returns (local_path, dataframe).
    Called once and shared across TC-1 to TC-5.
    """
    tmp_path = os.path.join(tempfile.gettempdir(), "employee_real_test")
    path = download_file(url=GDRIVE_URL, dest_path=tmp_path, max_retries=3)
    file_type = detect_file_type(path)
    df = parse_file(path, file_type)
    return path, file_type, df


def test_case_1_csv_download(path: str) -> bool:
    """
    TC-1: Verify the Google Drive file is downloaded successfully.
    Checks the file exists on disk and is not empty.
    """
    logger.info("TC-1: CSV file download ")
    try:
        # Confirm the file was actually saved to disk
        assert os.path.exists(path), "File not found on disk"

        # Confirm the file is not empty
        size = os.path.getsize(path)
        assert size > 0, "Downloaded file is empty"

        logger.info(f"  File path : {path}")
        logger.info(f"  File size : {size} bytes")
        logger.info("  TC-1 PASSED")
        return True
    except Exception as exc:
        logger.error(f"  TC-1 FAILED: {exc}")
        return False


def test_case_2_csv_extraction(path: str, file_type: str, df: pd.DataFrame) -> bool:
    """
    TC-2: Verify the real employee file is correctly extracted into a DataFrame.
    Checks row count, column count, and that data is readable.
    """
    logger.info("TC-2: CSV file extraction ")
    try:
        # Confirm DataFrame has rows
        assert len(df) > 0, "DataFrame has no rows"

        # Confirm DataFrame has columns
        assert len(df.columns) > 0, "DataFrame has no columns"

        logger.info(f"  Rows extracted    : {len(df)}")
        logger.info(f"  Columns extracted : {len(df.columns)}")
        logger.info(f"  Column names      : {list(df.columns)}")
        logger.info("  TC-2 PASSED")
        return True
    except Exception as exc:
        logger.error(f"  TC-2 FAILED: {exc}")
        return False


def test_case_3_file_type_validation(path: str, file_type: str) -> bool:
    """
    TC-3: Verify the actual downloaded file's type is correctly detected.
    Also confirms unsupported types are rejected.
    """
    logger.info("TC-3: File type validation ")
    try:
        # Check the real file's type is detected correctly
        assert file_type in ("csv", "excel"), f"Unexpected file type: {file_type}"
        logger.info(f"  Detected file type: {file_type}")

        # Confirm unsupported file types are still rejected
        try:
            detect_file_type("employee_data.pdf")
            return False  # Should never reach here
        except ValueError:
            pass  # Expected — .pdf must be rejected

        logger.info("  TC-3 PASSED")
        return True
    except Exception as exc:
        logger.error(f"  TC-3 FAILED: {exc}")
        return False


def test_case_4_data_structure_validation(df: pd.DataFrame) -> bool:
    """
    TC-4: Verify the actual employee data has all required columns.
    Also confirms a broken DataFrame (missing columns) is rejected.
    """
    logger.info("TC-4: Data structure validation ")
    try:
        # Validate the REAL downloaded DataFrame — must pass
        validated_df = validate_data_structure(df.copy())
        assert validated_df is not None, "Validation returned None"
        logger.info(f"  All required columns present in real data - OK")

        # Now test with a broken DataFrame — must be rejected
        broken_df = pd.DataFrame({"Wrong Column": [1, 2, 3]})
        try:
            validate_data_structure(broken_df)
            return False  # Should never reach here
        except ValueError:
            pass  # Expected — missing columns must raise error

        logger.info("  TC-4 PASSED")
        return True
    except Exception as exc:
        logger.error(f"  TC-4 FAILED: {exc}")
        return False


def test_case_5_missing_data_handling(df: pd.DataFrame) -> bool:
    """
    TC-5: Verify missing/null values in the actual data are handled correctly.
    Checks how many nulls exist and confirms pipeline does not crash.
    """
    logger.info("TC-5: Missing data handling   ")
    try:
        # Check for nulls in the real data
        null_counts = df.isnull().sum()
        total_nulls = null_counts.sum()
        logger.info(f"  Total null values in real data: {total_nulls}")

        if total_nulls > 0:
            logger.info(f"  Null breakdown:\n{null_counts[null_counts > 0]}")
        else:
            logger.info("  No null values found in real data")

        # Run validator on real data — must NOT crash on nulls
        result = validate_data_structure(df.copy())
        assert result is not None, "Validator returned None"

        logger.info("  TC-5 PASSED")
        return True
    except Exception as exc:
        logger.error(f"  TC-5 FAILED: {exc}")
        return False


def run_all_tests() -> None:
    """
    Downloads the real Google Drive file ONCE,
    then runs all 5 test cases using that real data.
    """
    logger.info("=" * 50)
    logger.info("Running all 5 test cases with ACTUAL data...")
    logger.info("=" * 50)

    # Download real file once — shared across all tests
    logger.info("Downloading actual employee file from Google Drive...")
    try:
        path, file_type, df = get_real_file()
        logger.info(f"Real file ready: {len(df)} rows, {len(df.columns)} columns")
        logger.info("=" * 50)
    except Exception as exc:
        logger.error(f"Could not download real file: {exc}")
        logger.error("All tests aborted.")
        return

    # Run all 5 tests using real data
    results = [
        test_case_1_csv_download(path),
        test_case_2_csv_extraction(path, file_type, df),
        test_case_3_file_type_validation(path, file_type),
        test_case_4_data_structure_validation(df),
        test_case_5_missing_data_handling(df),
    ]

    passed = sum(results)
    failed = len(results) - passed
    logger.info("=" * 50)
    logger.info(f"Results: {passed} passed | {failed} failed | {len(results)} total")
    logger.info("=" * 50)
