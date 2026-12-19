"""Run independently before attempting the exercise."""

import json
import unittest
from pathlib import Path

from akstar.ingest import build_incident_record

DATA = Path(__file__).resolve().parents[1] / "data" / "incidents.json"


class StarterTests(unittest.TestCase):
    def test_import_and_read_incidents(self):
        self.assertTrue(callable(build_incident_record))
        incidents = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertIsInstance(incidents, list)
        self.assertGreaterEqual(len(incidents), 2)
        ids = [item["incident_id"] for item in incidents]
        self.assertEqual(len(ids), len(set(ids)), "Repeated incident ID")
        for item in incidents:
            for key in ("incident_id", "service", "title", "error", "evidence",
                        "root_cause", "resolution"):
                self.assertIsInstance(item[key], str)
                self.assertTrue(item[key].strip(), f"Empty {key}")
