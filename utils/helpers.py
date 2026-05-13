import time
import random
import json
import csv
import os
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)

OUTPUT_DIR = "output"


def human_delay(min_sec: float = 2.0, max_sec: float = 6.0):
    """Sleep for a random duration to mimic human behaviour."""
    delay = random.uniform(min_sec, max_sec)
    logger.debug(f"Sleeping {delay:.1f}s")
    time.sleep(delay)


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_json(data, filename: str):
    ensure_output_dir()
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    logger.info(f"Saved JSON → {path}")
    return path


def save_csv(rows: list[dict], filename: str):
    ensure_output_dir()
    path = os.path.join(OUTPUT_DIR, filename)
    if not rows:
        logger.warning("No rows to save.")
        return path
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    logger.info(f"Saved CSV  → {path}")
    return path


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")
