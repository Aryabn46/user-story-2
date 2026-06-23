# settings.py
# -
# All configuration values in one place.
# Change the URL, retry count, or DB name here.
# -

# Google Drive download URL
GOOGLE_DRIVE_URL = (
    "https://drive.google.com/uc"
    "?id=1AWPf-pJodJKeHsARQK_RHiNsE8fjPCVK&export=download"
)

# Local file path (extension will be added automatically)
DOWNLOAD_PATH = "employee_data_download"

# How many times to retry a failed download
MAX_RETRIES = 3

# Seconds to wait between retries
RETRY_DELAY = 5

# SQLite database file name (acts as our data warehouse)
DB_PATH = "employee_warehouse.db"
TABLE_NAME = "employees"

# Every downloaded file must have these columns
REQUIRED_COLUMNS = [
    "Index",
    "User Id",
    "First Name",
    "Last Name",
    "Sex",
    "Email",
    "Phone",
    "Date of birth",
    "Job Title",
]