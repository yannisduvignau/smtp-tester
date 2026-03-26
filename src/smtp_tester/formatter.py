"""
Output formatters for smtp-tester.

This module provides different output formats including JSON for automation
and programmatic consumption.
"""

import json
from typing import Dict, Any
from datetime import datetime


def format_result_json(result, creds: dict) -> str:
    """
    Format SMTP test result as JSON.

    Args:
        result (SMTPTestResult): Test result object.
        creds (dict): Credential configuration used for testing.

    Returns:
        str: JSON-formatted test result.

    Examples:
        >>> result = run_smtp_test(creds)
        >>> json_output = format_result_json(result, creds)
        >>> data = json.loads(json_output)
        >>> print(data["success"])
        True
    """
    output = {
        "timestamp": datetime.now().isoformat(),
        "success": result.success,
        "provider": creds.get("preset_name", "Unknown"),
        "connection": {
            "host": creds["host"],
            "port": creds["port"],
            "encryption": creds["encryption"],
        },
        "authentication": {
            "username": creds["username"],
        },
        "email": {
            "from": creds["from_addr"],
            "to": creds["to_addr"],
            "subject": creds["subject"],
        },
        "latency_ms": result.latency_ms,
        "steps": [],
        "error": result.error,
    }

    # Add step details
    for label, status, detail in result.steps:
        output["steps"].append(
            {
                "label": label,
                "status": status,
                "detail": detail,
            }
        )

    return json.dumps(output, indent=2)


def format_batch_summary_json(results: list) -> str:
    """
    Format batch test results as JSON.

    Args:
        results (list): List of tuples (config_name, result, creds).

    Returns:
        str: JSON-formatted batch summary.

    Examples:
        >>> results = [("config1", result1, creds1), ("config2", result2, creds2)]
        >>> json_output = format_batch_summary_json(results)
        >>> data = json.loads(json_output)
        >>> print(len(data["results"]))
        2
    """
    total = len(results)
    passed = sum(1 for _, result, _ in results if result.success)
    failed = total - passed

    output = {
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": round((passed / total * 100) if total > 0 else 0, 2),
        },
        "results": [],
    }

    for config_name, result, creds in results:
        test_result = {
            "name": config_name,
            "success": result.success,
            "provider": creds.get("preset_name", "Unknown"),
            "host": creds["host"],
            "port": creds["port"],
            "encryption": creds["encryption"],
            "latency_ms": result.latency_ms,
            "error": result.error,
            "steps": [
                {"label": label, "status": status, "detail": detail}
                for label, status, detail in result.steps
            ],
        }
        output["results"].append(test_result)

    return json.dumps(output, indent=2)


def format_result_plain(result, creds: dict) -> Dict[str, Any]:
    """
    Format result as a dictionary for internal use.

    Args:
        result (SMTPTestResult): Test result object.
        creds (dict): Credential configuration.

    Returns:
        Dict[str, Any]: Dictionary representation of the result.
    """
    return {
        "success": result.success,
        "provider": creds.get("preset_name", "Unknown"),
        "host": creds["host"],
        "port": creds["port"],
        "encryption": creds["encryption"],
        "username": creds["username"],
        "from_addr": creds["from_addr"],
        "to_addr": creds["to_addr"],
        "latency_ms": result.latency_ms,
        "error": result.error,
        "steps": result.steps,
    }
