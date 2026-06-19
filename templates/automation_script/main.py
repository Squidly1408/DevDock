"""File automation script with scheduling and logging."""

import logging
import schedule
import time
from pathlib import Path
from tasks import clean_old_files, backup_folder

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("automation.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("automation")

# ── Configuration ──────────────────────────────────────────────────────────────
WATCH_FOLDER = Path("./watch")
BACKUP_FOLDER = Path("./backup")
CLEANUP_DAYS = 30      # Delete files older than this many days from watch/
RUN_INTERVAL_MIN = 60  # How often to run the tasks (minutes)


def run_tasks():
    logger.info("Running scheduled tasks…")
    WATCH_FOLDER.mkdir(exist_ok=True)
    BACKUP_FOLDER.mkdir(exist_ok=True)
    clean_old_files(WATCH_FOLDER, older_than_days=CLEANUP_DAYS)
    backup_folder(WATCH_FOLDER, BACKUP_FOLDER)
    logger.info("Tasks complete.")


if __name__ == "__main__":
    logger.info("Automation started. Interval: every %d minutes.", RUN_INTERVAL_MIN)
    run_tasks()  # Run immediately on start
    schedule.every(RUN_INTERVAL_MIN).minutes.do(run_tasks)
    while True:
        schedule.run_pending()
        time.sleep(10)
