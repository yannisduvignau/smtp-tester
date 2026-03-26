"""
Batch testing functionality for smtp-tester.

This module provides functionality to test multiple SMTP configurations
from YAML/JSON files for automation and CI/CD pipelines.
"""

import json
import yaml
from pathlib import Path
from typing import List, Dict, Any, Tuple
from .client import run_smtp_test, SMTPTestResult
from .providers import get_provider


def load_batch_config(config_file: str) -> List[Dict[str, Any]]:
    """
    Load batch configuration from YAML or JSON file.

    Args:
        config_file (str): Path to configuration file (.yaml, .yml, or .json).

    Returns:
        List[Dict[str, Any]]: List of configuration dictionaries.

    Raises:
        FileNotFoundError: If config file doesn't exist.
        ValueError: If file format is unsupported or invalid.

    Examples:
        >>> configs = load_batch_config("servers.yaml")
        >>> print(len(configs))
        3
    """
    config_path = Path(config_file)

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_file}")

    # Determine file format
    suffix = config_path.suffix.lower()

    try:
        with open(config_path, "r") as f:
            if suffix in [".yaml", ".yml"]:
                data = yaml.safe_load(f)
            elif suffix == ".json":
                data = json.load(f)
            else:
                raise ValueError(
                    f"Unsupported file format: {suffix}. Use .yaml, .yml, or .json"
                )
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML format: {e}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")

    # Validate structure
    if not isinstance(data, dict):
        raise ValueError("Config file must contain a dictionary/object")

    if "servers" not in data:
        raise ValueError("Config file must have a 'servers' key")

    if not isinstance(data["servers"], list):
        raise ValueError("'servers' must be a list/array")

    return data["servers"]


def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate a single server configuration.

    Args:
        config (Dict[str, Any]): Server configuration dictionary.

    Returns:
        bool: True if valid, False otherwise.

    Examples:
        >>> config = {"name": "test", "host": "smtp.example.com", ...}
        >>> validate_config(config)
        True
    """
    required_fields = ["host", "port", "encryption", "username", "password"]

    # Check required fields
    for field in required_fields:
        if field not in config:
            return False

    # Validate encryption value
    if config["encryption"] not in ["ssl", "starttls", "none"]:
        return False

    # Validate port is numeric
    try:
        int(config["port"])
    except (ValueError, TypeError):
        return False

    return True


def prepare_credentials(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prepare credentials dictionary from config for testing.

    Args:
        config (Dict[str, Any]): Server configuration from batch file.

    Returns:
        Dict[str, Any]: Complete credentials dictionary for run_smtp_test.

    Examples:
        >>> config = {"host": "smtp.gmail.com", "port": 587, ...}
        >>> creds = prepare_credentials(config)
        >>> print(creds["host"])
        smtp.gmail.com
    """
    # Get preset if specified
    preset_name = config.get("preset", "Custom")
    if config.get("preset"):
        provider = get_provider(config["preset"])
        if provider:
            preset_name = provider["name"]

    # Build credentials
    creds = {
        "host": config["host"],
        "port": int(config["port"]),
        "encryption": config["encryption"],
        "username": config["username"],
        "password": config["password"],
        "from_addr": config.get("from_addr", config["username"]),
        "to_addr": config.get("to_addr", config["username"]),
        "subject": config.get("subject", "[SMTP Batch Test]"),
        "preset_name": preset_name,
    }

    return creds


def run_batch_tests(
    config_file: str, fail_fast: bool = False
) -> List[Tuple[str, SMTPTestResult, Dict]]:
    """
    Run SMTP tests for all configurations in batch file.

    Args:
        config_file (str): Path to batch configuration file.
        fail_fast (bool): Stop on first failure if True.

    Returns:
        List[Tuple[str, SMTPTestResult, Dict]]: List of (name, result, creds) tuples.

    Raises:
        FileNotFoundError: If config file doesn't exist.
        ValueError: If config is invalid.

    Examples:
        >>> results = run_batch_tests("servers.yaml")
        >>> for name, result, creds in results:
        ...     print(f"{name}: {'PASS' if result.success else 'FAIL'}")
        gmail: PASS
        sendgrid: PASS
    """
    # Load configurations
    configs = load_batch_config(config_file)

    results = []

    for idx, config in enumerate(configs):
        # Get name or generate one
        config_name = config.get("name", f"Server {idx + 1}")

        # Validate config
        if not validate_config(config):
            # Create a failed result for invalid config
            from .client import SMTPTestResult

            result = SMTPTestResult()
            result.add("Validation", "fail", "Invalid configuration")
            result.error = "Configuration validation failed"
            result.success = False

            results.append(
                (
                    config_name,
                    result,
                    {"host": config.get("host", "unknown"), "preset_name": "Invalid"},
                )
            )

            if fail_fast:
                break

            continue

        # Prepare credentials
        try:
            creds = prepare_credentials(config)
        except Exception as e:
            result = SMTPTestResult()
            result.add("Preparation", "fail", str(e))
            result.error = f"Failed to prepare credentials: {e}"
            result.success = False

            results.append((config_name, result, {"host": "unknown", "preset_name": "Error"}))

            if fail_fast:
                break

            continue

        # Run test
        try:
            result = run_smtp_test(creds)
            results.append((config_name, result, creds))

            if fail_fast and not result.success:
                break

        except Exception as e:
            result = SMTPTestResult()
            result.add("Test Execution", "fail", str(e))
            result.error = f"Test failed with exception: {e}"
            result.success = False

            results.append((config_name, result, creds))

            if fail_fast:
                break

    return results
