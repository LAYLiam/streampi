import datetime
import csv
import os

UPDATE = "UPDATE"
ACTION = "ACTION"
VISIT = "VISIT"

STARTED = "STARTED"
IN_PROGRESS = "IN PROGRESS"
COMPLETE = "COMPLETE"
FAILED = "FAILED"
RUNNING = "RUNNING"

def write(catergory: str, origin: str, message: str, status: str) -> None:
    filename = f"src/logs/{datetime.datetime.now().strftime("%Y-%m")}.csv"
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")

    with open(filename, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([timestamp, origin, catergory, message, status])