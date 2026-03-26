"""
Tests for provider presets and configurations.
"""

import pytest
from smtp_tester.providers import PRESETS, get_provider, list_providers


class TestProviders:
    """Test suite for provider preset functionality."""

    def test_presets_exist(self):
        """Test that PRESETS dictionary is populated."""
        assert len(PRESETS) > 0
        assert "gmail" in PRESETS
        assert "custom" in PRESETS

    def test_gmail_preset(self):
        """Test Gmail preset configuration."""
        gmail = PRESETS["gmail"]
        assert gmail["name"] == "Gmail"
        assert gmail["host"] == "smtp.gmail.com"
        assert gmail["port_ssl"] == 465
        assert gmail["port_tls"] == 587
        assert gmail["icon"] == "📧"

    def test_sendgrid_preset(self):
        """Test SendGrid preset configuration."""
        sendgrid = PRESETS["sendgrid"]
        assert sendgrid["name"] == "SendGrid"
        assert sendgrid["host"] == "smtp.sendgrid.net"
        assert "apikey" in sendgrid["note"].lower()

    def test_custom_preset(self):
        """Test custom SMTP preset."""
        custom = PRESETS["custom"]
        assert custom["name"] == "Custom SMTP"
        assert custom["host"] == ""

    def test_get_provider_by_key(self):
        """Test retrieving provider by key."""
        provider = get_provider("gmail")
        assert provider is not None
        assert provider["name"] == "Gmail"

    def test_get_provider_invalid_key(self):
        """Test retrieving provider with invalid key."""
        provider = get_provider("nonexistent")
        assert provider is None

    def test_list_providers(self):
        """Test listing all providers."""
        providers = list_providers()
        assert len(providers) > 0
        assert "gmail" in providers
        assert "sendgrid" in providers
        assert "custom" not in providers  # custom should be excluded

    def test_all_presets_have_required_fields(self):
        """Test that all presets have required fields."""
        required_fields = ["name", "host", "note", "color", "icon", "cli_name"]
        for key, preset in PRESETS.items():
            for field in required_fields:
                assert field in preset, f"Preset '{key}' missing field '{field}'"

    def test_preset_ports(self):
        """Test that presets have valid port configurations."""
        for key, preset in PRESETS.items():
            if key == "custom":
                continue
            # At least one port should be configured
            assert (
                preset.get("port_ssl") or preset.get("port_tls")
            ), f"Preset '{key}' has no ports configured"
