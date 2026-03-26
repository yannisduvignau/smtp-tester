"""
smtp-tester - Battle-test any SMTP server in seconds.

A lightweight, professional-grade console tool to verify SMTP connectivity,
authentication, and email sending capabilities for any SMTP server.

Supports popular providers like Gmail, Outlook, SendGrid, and more.
"""

__version__ = "1.0.0"
__author__ = "Yannis Duvignau"
__email__ = "yduvignau@snapp.fr"
__license__ = "MIT"

from .client import run_smtp_test, SMTPTestResult, build_email
from .providers import PRESETS, get_provider, list_providers
from .batch import run_batch_tests, load_batch_config
from .formatter import format_result_json, format_batch_summary_json

__all__ = [
    "run_smtp_test",
    "SMTPTestResult",
    "build_email",
    "PRESETS",
    "get_provider",
    "list_providers",
    "run_batch_tests",
    "load_batch_config",
    "format_result_json",
    "format_batch_summary_json",
    "__version__",
]
