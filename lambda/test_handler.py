"""Run: python -m unittest discover -s lambda -p 'test_*.py'"""
import importlib.util
import json
import os
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch, MagicMock
from zoneinfo import ZoneInfo


class BookingInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("booking_handler", Path(__file__).with_name("handler.py"))
        cls.handler = importlib.util.module_from_spec(spec)
        with patch.dict(os.environ, {"BOOKINGS_TABLE": "test-bookings"}), patch("boto3.resource"):
            spec.loader.exec_module(cls.handler)

    def setUp(self):
        self.handler.TABLE = MagicMock()
        self.data = {
            "date": (datetime.now(ZoneInfo("Asia/Tokyo")).date() + timedelta(days=1)).isoformat(),
            "time": "09:00", "name": " User ", "email": " USER@example.com "
        }

    def submit(self):
        return self.handler.create_booking({"body": json.dumps(self.data)})

    def test_invalid_names_and_emails(self):
        for field in ("name", "email"):
            original = self.data[field]
            for invalid in (None, True, 123, [], {}):
                with self.subTest(field=field, value=invalid):
                    self.data[field] = invalid
                    self.assertEqual(self.submit()["statusCode"], 400)
            self.data[field] = original
        self.handler.TABLE.put_item.assert_not_called()

    def test_valid_strings_are_normalized(self):
        self.assertEqual(self.submit()["statusCode"], 201)
        item = self.handler.TABLE.put_item.call_args.kwargs["Item"]
        self.assertEqual(item["customer_name"], "User")
        self.assertEqual(item["customer_email"], "user@example.com")
