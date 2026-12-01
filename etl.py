"""Summarize solar generation readings by site and calendar date."""

import argparse
import csv
import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from pathlib import Path
from time import perf_counter

FIELDS = {"reading_id", "site", "date", "watt_hours"}


def extract(source):
    """Read CSV rows and require the documented input fields."""
    with source.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if not FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain reading_id, site, date, and watt_hours")
        return list(reader)


def transform(rows):
    """Keep the first valid row per ID and total integer watt-hours."""
    totals = defaultdict(int)
    seen = set()
    invalid = duplicates = 0
    for row in rows:
        reading_id = (row["reading_id"] or "").strip()
        site = (row["site"] or "").strip().casefold()
        day = (row["date"] or "").strip()
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError("Expected YYYY-MM-DD")
            watt_hours = int(row["watt_hours"] or "")
            if not reading_id or not site or watt_hours < 0:
                raise ValueError("Invalid reading")
        except ValueError:
            invalid += 1
            continue
        if reading_id in seen:
            duplicates += 1
            continue
        seen.add(reading_id)
        totals[day, site] += watt_hours
    summary = [
        {"date": day, "site": site, "watt_hours": total}
        for (day, site), total in sorted(totals.items())
    ]
    return summary, invalid, duplicates


def load(summary, destination):
    """Save the daily totals to the requested JSON file."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


def load_database(summary, destination):
    """Replace the daily totals in one SQLite transaction."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(destination)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS daily_generation (
                date TEXT NOT NULL,
                site TEXT NOT NULL,
                watt_hours INTEGER NOT NULL CHECK (watt_hours >= 0),
                PRIMARY KEY (date, site)
            )
        """)
        connection.execute("DELETE FROM daily_generation")
        connection.executemany(
            "INSERT INTO daily_generation VALUES (:date, :site, :watt_hours)",
            summary,
        )


def run(source, destination, database=None):
    """Execute the three ETL stages and report counts."""
    start = perf_counter()
    rows = extract(source)
    summary, invalid, duplicates = transform(rows)
    if database is not None:
        load_database(summary, database)
    load(summary, destination)
    print(
        f"read={len(rows)} invalid={invalid} duplicates={duplicates} "
        f"written={len(summary)} elapsed_seconds={perf_counter() - start:.3f}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/readings.csv"))
    parser.add_argument("--output", type=Path, default=Path("/output/daily.json"))
    parser.add_argument("--database", type=Path, help="Also write daily totals to SQLite")
    args = parser.parse_args()
    run(args.input, args.output, args.database)
