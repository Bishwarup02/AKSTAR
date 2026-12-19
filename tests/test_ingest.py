"""Checks for the first implementation task."""

import json
import unittest
from pathlib import Path

from akstar.ingest import build_incident_record

DATA = Path(__file__).resolve().parents[1] / "data" / "incidents.json"


class IncidentRecordTests(unittest.TestCase):
    def test_retrieval_record(self):
        incidents = json.loads(DATA.read_text(encoding="utf-8"))
        for item in incidents:
            original = item.copy()
            record = build_incident_record(item)
            self.assertEqual(item, original, "Leave the historical incident unchanged")
            self.assertIsInstance(record, dict)
            self.assertEqual(set(record), {"id", "text", "metadata"})
            self.assertEqual(record["id"], item["incident_id"])
            self.assertEqual(record["metadata"], {
                "source_type": "synthetic_incident",
                "service": item["service"],
            })
            self.assertEqual(
                record["text"],
                f'{item["title"]}\n{item["error"]}\n{item["evidence"]}',
                "Keep the three original fields in order, one per line",
            )

    def test_handles_a_different_service_and_multiline_log(self):
        sample = {
            "incident_id": "TEST-003",
            "service": "catalog-api",
            "title": "Search unavailable",
            "error": "Request failed\n  Caused by: java.net.ConnectException",
            "evidence": "Only the search endpoint failed.",
            "root_cause": "Wrong port in the service configuration.",
            "resolution": "Corrected the port.",
        }
        record = build_incident_record(sample)
        self.assertEqual(record["id"], "TEST-003")
        self.assertEqual(record["metadata"]["service"], "catalog-api")
        self.assertEqual(
            record["text"],
            "Search unavailable\nRequest failed\n  Caused by: java.net.ConnectException"
            "\nOnly the search endpoint failed.",
        )
