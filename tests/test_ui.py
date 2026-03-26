"""
Tests for UI utilities and terminal output.
"""

import pytest
from smtp_tester.ui import ICONS, COLORS


class TestUIConstants:
    """Test suite for UI constants."""

    def test_icons_defined(self):
        """Test that status icons are defined."""
        assert "ok" in ICONS
        assert "fail" in ICONS
        assert "warn" in ICONS
        assert "skip" in ICONS

    def test_colors_defined(self):
        """Test that status colors are defined."""
        assert "ok" in COLORS
        assert "fail" in COLORS
        assert "warn" in COLORS
        assert "skip" in COLORS

    def test_icons_not_empty(self):
        """Test that icons are not empty strings."""
        for status, icon in ICONS.items():
            assert icon, f"Icon for status '{status}' is empty"

    def test_colors_not_empty(self):
        """Test that colors are not empty strings."""
        for status, color in COLORS.items():
            assert color, f"Color for status '{status}' is empty"
