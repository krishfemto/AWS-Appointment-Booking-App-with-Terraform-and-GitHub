"""HTTP API handler for the Slotly appointment booking demo."""

import json
import os
import re
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

TABLE_NAME = os.environ["BOOKINGS_TABLE"]
TABLE = boto3.resource("dynamodb").Table(TABLE_NAME)
AVAILABLE_TIMES = [
    "09:00", "09:30", "10:00", "10:30", "11:00", "11:30",
    "13:00", "13:30", "14:00", "14:30", "15:00", "15:30",
]
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"content-type": "application/json; charset=utf-8"},
        "body": json.dumps(body, ensure_ascii=False),
    }


def parse_body(event):
    try:
        return json.loads(event.get("body") or "{}")
    except (TypeError, json.JSONDecodeError):
        return None


def valid_date(value):
    try:
        parsed = date.fromisoformat(value)
        today_in_japan = datetime.now(ZoneInfo("Asia/Tokyo")).date()
        return parsed.isoformat() == value and parsed >= today_in_japan
    except (TypeError, ValueError):
        return False


def list_slots(query):
    booking_date = query.get("date", "")
    if not valid_date(booking_date):
        return response(400, {"message": "Choose a valid date from today onward."})

    result = TABLE.query(
        KeyConditionExpression=Key("booking_date").eq(booking_date),
        ProjectionExpression="booking_time",
    )
    booked_times = sorted(item["booking_time"] for item in result.get("Items", []))
    current = datetime.now(ZoneInfo("Asia/Tokyo"))
    visible_times = AVAILABLE_TIMES
    if booking_date == current.date().isoformat():
        current_hhmm = current.strftime("%H:%M")
        visible_times = [time for time in AVAILABLE_TIMES if time > current_hhmm or time in booked_times]
    return response(200, {"date": booking_date, "times": visible_times, "bookedTimes": booked_times})


def create_booking(event):
    data = parse_body(event)
    if not isinstance(data, dict):
        return response(400, {"message": "Send booking details as JSON."})

    booking_date = data.get("date", "")
    booking_time = data.get("time", "")
    raw_name = data.get("name")
    raw_email = data.get("email")
    if not isinstance(raw_name, str) or not isinstance(raw_email, str):
        return response(400, {"message": "Name and email must be strings."})
    name = raw_name.strip()
    email = raw_email.strip().lower()
    if not valid_date(booking_date):
        return response(400, {"message": "Choose a valid date from today onward."})
    if booking_time not in AVAILABLE_TIMES:
        return response(400, {"message": "Choose one of the available appointment times."})
    now_in_japan = datetime.now(ZoneInfo("Asia/Tokyo"))
    if booking_date == now_in_japan.date().isoformat() and booking_time <= now_in_japan.strftime("%H:%M"):
        return response(400, {"message": "Choose a future appointment time."})
    if not name or len(name) > 80:
        return response(400, {"message": "Enter a name with 1 to 80 characters."})
    if len(email) > 254 or not EMAIL_RE.fullmatch(email):
        return response(400, {"message": "Enter a valid email address."})

    try:
        TABLE.put_item(
            Item={
                "booking_date": booking_date,
                "booking_time": booking_time,
                "customer_name": name,
                "customer_email": email,
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
            ConditionExpression="attribute_not_exists(booking_date) AND attribute_not_exists(booking_time)",
        )
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
            return response(409, {"message": "That time was just booked. Please choose another."})
        raise

    return response(201, {"message": "Booking confirmed.", "date": booking_date, "time": booking_time})


def handler(event, _context):
    method = event.get("requestContext", {}).get("http", {}).get("method", "GET")
    path = event.get("rawPath", "/")
    if method == "OPTIONS":
        return response(204, {})
    if method == "GET" and path.endswith("/api/slots"):
        return list_slots(event.get("queryStringParameters") or {})
    if method == "POST" and path.endswith("/api/bookings"):
        return create_booking(event)
    return response(404, {"message": "Route not found."})
