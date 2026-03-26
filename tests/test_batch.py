"""
Tests for batch testing functionality.
"""

import json
import pytest
from pathlib import Path
from smtp_tester.batch import (
    load_batch_config,
    validate_config,
    prepare_credentials,
)


class TestLoadBatchConfig:
    """Test suite for loading batch configurations."""

    def test_load_missing_file(self):
        """Test loading non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            load_batch_config("nonexistent.yaml")

    def test_validate_config_valid(self):
        """Test validation of valid configuration."""
        config = {
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "starttls",
            "username": "user",
            "password": "pass",
        }
        assert validate_config(config) is True

    def test_validate_config_missing_field(self):
        """Test validation fails with missing field."""
        config = {
            "host": "smtp.example.com",
            "port": 587,
            # missing encryption, username, password
        }
        assert validate_config(config) is False

    def test_validate_config_invalid_encryption(self):
        """Test validation fails with invalid encryption."""
        config = {
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "invalid",
            "username": "user",
            "password": "pass",
        }
        assert validate_config(config) is False

    def test_validate_config_invalid_port(self):
        """Test validation fails with non-numeric port."""
        config = {
            "host": "smtp.example.com",
            "port": "not-a-number",
            "encryption": "starttls",
            "username": "user",
            "password": "pass",
        }
        assert validate_config(config) is False


class TestPrepareCredentials:
    """Test suite for credential preparation."""

    def test_prepare_credentials_basic(self):
        """Test basic credential preparation."""
        config = {
            "host": "smtp.gmail.com",
            "port": 587,
            "encryption": "starttls",
            "username": "test@gmail.com",
            "password": "password",
        }

        creds = prepare_credentials(config)

        assert creds["host"] == "smtp.gmail.com"
        assert creds["port"] == 587
        assert creds["encryption"] == "starttls"
        assert creds["username"] == "test@gmail.com"
        assert creds["from_addr"] == "test@gmail.com"  # defaults to username
        assert creds["to_addr"] == "test@gmail.com"  # defaults to username

    def test_prepare_credentials_with_preset(self):
        """Test credential preparation with preset."""
        config = {
            "preset": "gmail",
            "host": "smtp.gmail.com",
            "port": 587,
            "encryption": "starttls",
            "username": "test@gmail.com",
            "password": "password",
        }

        creds = prepare_credentials(config)

        assert creds["preset_name"] == "Gmail"

    def test_prepare_credentials_custom_addresses(self):
        """Test credential preparation with custom addresses."""
        config = {
            "host": "smtp.example.com",
            "port": 587,
            "encryption": "starttls",
            "username": "user",
            "password": "pass",
            "from_addr": "sender@example.com",
            "to_addr": "recipient@example.com",
            "subject": "Custom Subject",
        }

        creds = prepare_credentials(config)

        assert creds["from_addr"] == "sender@example.com"
        assert creds["to_addr"] == "recipient@example.com"
        assert creds["subject"] == "Custom Subject"
