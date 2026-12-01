import datetime
import csv
import os

# Categories
UPDATE = "UPDATE"
ACTION = "ACTION"
VISIT = "VISIT"

# Statuses
STARTED = "STARTED"
IN_PROGRESS = "IN PROGRESS"
COMPLETE = "COMPLETE"
FAILED = "FAILED"
RUNNING = "RUNNING"

def write(catergory: str, origin: str, message: str, status: str) -> None:
    """Saves a log entry to a csv file in /logs.
       A new log file is created daily.

    Args:
        catergory (str): type of log.
        origin (str): where the log came from (filename.method).
        message (str): useful description of what happened.
        status (str): status of the log.
    """
    filename = f"src/logs/{datetime.datetime.now().strftime("%Y-%m-%d")}.csv"
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")

    with open(filename, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([timestamp, origin, catergory, message, status])