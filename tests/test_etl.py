import contextlib
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from etl import extract, load, run, transform

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/readings.csv"


class PipelineTests(unittest.TestCase):
    def test_extract_reads_sample_fields(self):
        rows = extract(SAMPLE)
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[0], {
            "reading_id": "R01", "site": "North",
            "date": "2026-10-01", "watt_hours": "1500",
        })

    def test_transform_normalizes_site_and_deduplicates_before_summing(self):
        rows = extract(SAMPLE)[:3]
        self.assertEqual(transform(rows), ([
            {"date": "2026-10-01", "site": "north", "watt_hours": 1750},
        ], 0, 1))

    def test_missing_negative_and_invalid_dates_are_rejected(self):
        rows = extract(SAMPLE)[5:7]
        rows.append(dict(rows[0], date="2026-02-30", watt_hours="10"))
        self.assertEqual(transform(rows), ([], 3, 0))

    def test_load_preserves_expected_fields_and_values(self):
        summary = [{"date": "2026-10-02", "site": "south", "watt_hours": 0}]
        with TemporaryDirectory() as temp:
            output = Path(temp) / "nested/daily.json"
            load(summary, output)
            self.assertEqual(json.loads(output.read_text()), summary)

    def test_complete_sample_matches_expected_output(self):
        expected = json.loads((ROOT / "expected/daily.json").read_text())
        with TemporaryDirectory() as temp:
            output = Path(temp) / "daily.json"
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                run(SAMPLE, output)
            self.assertEqual(json.loads(output.read_text()), expected)
            self.assertIn("read=8 invalid=2 duplicates=1 written=4", log.getvalue())

    def test_database_matches_json_and_replaces_prior_rows(self):
        import sqlite3

        from contextlib import closing

        from etl import load_database

        with TemporaryDirectory() as temp:
            base = Path(temp)
            database = base / "daily.sqlite"
            load_database([{"date": "2020-01-01", "site": "old", "watt_hours": 1}], database)
            output = base / "daily.json"
            run(SAMPLE, output, database)
            with closing(sqlite3.connect(database)) as connection:
                rows = connection.execute(
                    "SELECT date, site, watt_hours FROM daily_generation ORDER BY date, site"
                ).fetchall()
            expected = json.loads(output.read_text())
            self.assertEqual(rows, [(r["date"], r["site"], r["watt_hours"]) for r in expected])
