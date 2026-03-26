"""
Tests for output formatter functionality.
"""

import json
import pytest
from smtp_tester.formatter import (
    format_result_json,
    format_batch_summary_json,
    format_result_plain,
)
from smtp_tester.client import SMTPTestResult


class TestFormatResultJson:
    """Test suite for JSON result formatting."""

    def test_format_result_json_basic(self):
        """Test basic JSON result formatting."""
        result = SMTPTestResult()
        result.success = True
        result.latency_ms = 150
        result.add("TCP Connect", "ok", "Connected")

        creds = {
            "host": "smtp.gmail.com",
            "port": 587,
            "encryption": "starttls",
            "username": "test@gmail.com",
            "password": "password",
            "from_addr": "test@gmail.com",
            "to_addr": "recipient@example.com",
            "subject": "Test",
            "preset_name": "Gmail",
        }

        json_output = format_result_json(result, creds)
        data = json.loads(json_output)

        assert data["success"] is True
        assert data["provider"] == "Gmail"
        assert data["connection"]["host"] == "smtp.gmail.com"
        assert data["connection"]["port"] == 587
        assert data["latency_ms"] == 150
        assert len(data["steps"]) == 1
        assert data["steps"][0]["label"] == "TCP Connect"

    def test_format_result_json_with_error(self):
        """Test JSON formatting with error."""
        result = SMTPTestResult()
        result.success = False
        result.error = "Authentication failed"
        result.add("Auth", "fail", "Invalid password")

        creds = {
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "starttls",
            "username": "user",
            "password": "pass",
            "from_addr": "user@example.com",
            "to_addr": "test@example.com",
            "subject": "Test",
            "preset_name": "Custom",
        }

        json_output = format_result_json(result, creds)
        data = json.loads(json_output)

        assert data["success"] is False
        assert data["error"] == "Authentication failed"


class TestFormatBatchSummaryJson:
    """Test suite for batch JSON formatting."""

    def test_format_batch_summary_json(self):
        """Test batch summary JSON formatting."""
        result1 = SMTPTestResult()
        result1.success = True
        result1.latency_ms = 100
        result1.add("Test", "ok", "Passed")

        result2 = SMTPTestResult()
        result2.success = False
        result2.error = "Failed"
        result2.add("Test", "fail", "Error")

        creds1 = {
            "host": "smtp1.example.com",
            "port": 587,
            "encryption": "starttls",
            "preset_name": "Gmail",
        }

        creds2 = {
            "host": "smtp2.example.com",
            "port": 465,
            "encryption": "ssl",
            "preset_name": "SendGrid",
        }

        results = [("Config1", result1, creds1), ("Config2", result2, creds2)]

        json_output = format_batch_summary_json(results)
        data = json.loads(json_output)

        assert data["summary"]["total"] == 2
        assert data["summary"]["passed"] == 1
        assert data["summary"]["failed"] == 1
        assert data["summary"]["pass_rate"] == 50.0
        assert len(data["results"]) == 2
        assert data["results"][0]["name"] == "Config1"
        assert data["results"][0]["success"] is True


class TestFormatResultPlain:
    """Test suite for plain dictionary formatting."""

    def test_format_result_plain(self):
        """Test plain dictionary formatting."""
        result = SMTPTestResult()
        result.success = True
        result.latency_ms = 200

        creds = {
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "starttls",
            "username": "user",
            "from_addr": "user@example.com",
            "to_addr": "test@example.com",
            "preset_name": "Test",
        }

        plain = format_result_plain(result, creds)

        assert plain["success"] is True
        assert plain["host"] == "smtp.example.com"
        assert plain["port"] == 587
        assert plain["latency_ms"] == 200
