# alert.py
# -
# Sends a failure alert when something goes wrong.
# Currently just logs it. Add Slack / email below.
# -

import logging

logger = logging.getLogger(__name__)


def notify_failure(message: str) -> None:
    """Log a critical failure alert."""
    logger.critical(f"ALERT: {message}")

    # Uncomment to send a Slack message
    # import requests
    # requests.post("https://hooks.slack.com/services/XXX/YYY/ZZZ",
    #               json={"text": message})
