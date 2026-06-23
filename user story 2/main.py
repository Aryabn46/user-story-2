# main.py
# -
# Entry point. Runs the full pipeline:
#   Download → Detect → Parse → Validate → Load
#
# Run pipeline:   python main.py
# Run tests:      python main.py --test
# -

import sys
import logging

# Set up logging (console + file)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("scraper.log"),
    ],
)
logger = logging.getLogger(__name__)

from file_downloader import download_file
from file_parser import detect_file_type, parse_file
from data_validator import validate_data_structure
from db_loader import load_to_warehouse
from test_runner import run_all_tests


def main():
    logger.info("=" * 50)
    logger.info("Employee Scraper — starting")
    logger.info("=" * 50)

    # Step 1: Download the file from Google Drive
    local_file = download_file()

    # Step 2: Detect if it's CSV or Excel
    file_type = detect_file_type(local_file)

    # Step 3: Parse into a DataFrame
    df = parse_file(local_file, file_type)

    # Step 4: Validate columns and data quality
    df = validate_data_structure(df)

    # Step 5: Load into the database
    load_to_warehouse(df)

    logger.info("Pipeline completed successfully")


if __name__ == "__main__":
    if "--test" in sys.argv:
        run_all_tests()
    else:
        main()
