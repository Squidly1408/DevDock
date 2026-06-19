"""Reusable automation task functions."""

import logging
import shutil
import time
from pathlib import Path

logger = logging.getLogger("automation.tasks")


def clean_old_files(folder: Path, older_than_days: int = 30):
    """Delete files in *folder* that haven't been modified in *older_than_days* days."""
    cutoff = time.time() - older_than_days * 86400
    deleted = 0
    for f in folder.rglob("*"):
        if f.is_file() and f.stat().st_mtime < cutoff:
            logger.info("Deleting old file: %s", f)
            f.unlink()
            deleted += 1
    logger.info("Cleaned %d old file(s) from %s", deleted, folder)


def backup_folder(src: Path, dest: Path):
    """Copy all files from *src* into a timestamped subdirectory of *dest*."""
    import datetime
    tag = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    target = dest / tag
    if any(src.rglob("*")):
        shutil.copytree(src, target)
        logger.info("Backed up %s → %s", src, target)
    else:
        logger.info("Nothing to back up in %s", src)
