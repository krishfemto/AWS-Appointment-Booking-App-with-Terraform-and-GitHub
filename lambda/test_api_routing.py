"""Offline route tests. Install boto3, then run python -m unittest discover -s lambda."""
import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch


class ApiRoutingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            "route_test_handler", Path(__file__).with_name("handler.py")
        )
        cls.api = importlib.util.module_from_spec(spec)
        with patch.dict(os.environ, {"BOOKINGS_TABLE": "test-bookings"}), patch("boto3.resource"):
            spec.loader.exec_module(cls.api)

    def event(self, method, path, body=None):
        return {"requestContext": {"http": {"method": method}},
                "rawPath": path, "body": body}

    def test_unknown_route(self):
        result = self.api.handler(self.event("GET", "/unknown"), None)
        self.assertEqual(result["statusCode"], 404)
        self.assertEqual(json.loads(result["body"])["message"], "Route not found.")

    def test_invalid_date(self):
        result = self.api.handler(self.event("GET", "/api/slots"), None)
        self.assertEqual(result["statusCode"], 400)

    def test_malformed_booking_json(self):
        result = self.api.handler(self.event("POST", "/api/bookings", "{bad"), None)
        self.assertEqual(result["statusCode"], 400)

    def test_non_object_booking_json(self):
        result = self.api.handler(self.event("POST", "/api/bookings", "[]"), None)
        self.assertEqual(result["statusCode"], 400)

    def test_options_preflight(self):
        result = self.api.handler(self.event("OPTIONS", "/api/bookings"), None)
        self.assertEqual(result["statusCode"], 204)
