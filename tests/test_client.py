"""
Tests for SMTP client and testing logic.
"""

import pytest
from smtp_tester.client import SMTPTestResult, build_email


class TestSMTPTestResult:
    """Test suite for SMTPTestResult class."""

    def test_init(self):
        """Test SMTPTestResult initialization."""
        result = SMTPTestResult()
        assert result.steps == []
        assert result.success is False
        assert result.error is None
        assert result.latency_ms is None

    def test_add_step(self):
        """Test adding steps to result."""
        result = SMTPTestResult()
        result.add("TCP Connect", "ok", "Connected successfully")
        
        assert len(result.steps) == 1
        assert result.steps[0] == ("TCP Connect", "ok", "Connected successfully")

    def test_add_multiple_steps(self):
        """Test adding multiple steps."""
        result = SMTPTestResult()
        result.add("TCP Connect", "ok", "Connected")
        result.add("Authentication", "ok", "Logged in")
        result.add("Send Email", "ok", "Sent")
        
        assert len(result.steps) == 3
        assert result.steps[1][0] == "Authentication"


class TestBuildEmail:
    """Test suite for email building functionality."""

    def test_build_email_basic(self):
        """Test basic email construction."""
        creds = {
            "subject": "Test Subject",
            "from_addr": "sender@example.com",
            "to_addr": "recipient@example.com",
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "starttls",
            "username": "testuser",
            "preset_name": "Test Provider",
        }
        
        msg = build_email(creds)
        
        assert msg["Subject"] == "Test Subject"
        assert msg["From"] == "sender@example.com"
        assert msg["To"] == "recipient@example.com"
        assert msg["Date"] is not None
        assert msg["Message-ID"] is not None

    def test_build_email_multipart(self):
        """Test that email has both plain and HTML parts."""
        creds = {
            "subject": "Test",
            "from_addr": "test@example.com",
            "to_addr": "user@example.com",
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "starttls",
            "username": "testuser",
            "preset_name": "Test",
        }
        
        msg = build_email(creds)
        
        # Check that message is multipart
        assert msg.is_multipart()
        
        # Get parts
        parts = msg.get_payload()
        assert len(parts) >= 2
        
        # Should have plain text and HTML
        content_types = [part.get_content_type() for part in parts]
        assert "text/plain" in content_types
        assert "text/html" in content_types

    def test_build_email_contains_config_info(self):
        """Test that email contains configuration information."""
        creds = {
            "subject": "Test",
            "from_addr": "test@example.com",
            "to_addr": "user@example.com",
            "host": "smtp.gmail.com",
            "port": 587,
            "encryption": "starttls",
            "username": "testuser",
            "preset_name": "Gmail",
        }
        
        msg = build_email(creds)
        
        # Get message body
        body = msg.as_string()
        
        # Check that important config details are in the email
        assert "Gmail" in body
        assert "smtp.gmail.com" in body
        assert "587" in body
        assert "STARTTLS" in body.upper()
