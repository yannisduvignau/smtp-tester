"""
SMTP client and testing logic.

This module contains the core functionality for testing SMTP connections,
authentication, and email sending capabilities.
"""

import smtplib
import ssl
import socket
import time
import traceback
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid
from datetime import datetime


class SMTPTestResult:
    """
    Container for SMTP test results.

    Stores the outcome of each test step, overall success status,
    error messages, and performance metrics.

    Attributes:
        steps (list): List of tuples (label, status, detail) for each test step.
        success (bool): Whether all tests passed successfully.
        error (str): Error message if any test failed.
        latency_ms (int): Round-trip latency in milliseconds.

    Examples:
        >>> result = SMTPTestResult()
        >>> result.add("TCP Connect", "ok", "Connected in 50ms")
        >>> result.success = True
        >>> result.latency_ms = 150
    """

    def __init__(self):
        """Initialize an empty test result."""
        self.steps = []
        self.success = False
        self.error = None
        self.latency_ms = None

    def add(self, label: str, status: str, detail: str = ""):
        """
        Add a test step result.

        Args:
            label (str): Step label/name.
            status (str): Status code ('ok', 'fail', 'warn', 'skip').
            detail (str): Additional details about the step result.

        Examples:
            >>> result = SMTPTestResult()
            >>> result.add("Authentication", "ok", "Logged in successfully")
        """
        self.steps.append((label, status, detail))


def build_email(creds: dict) -> MIMEMultipart:
    """
    Build a test email message.

    Creates a multipart email with both plain text and HTML versions,
    including test information and configuration summary.

    Args:
        creds (dict): Credential configuration containing email details.

    Returns:
        MIMEMultipart: Constructed email message ready to send.

    Examples:
        >>> creds = {"subject": "Test", "from_addr": "test@example.com", ...}
        >>> msg = build_email(creds)
        >>> print(msg["Subject"])
        Test
    """
    msg = MIMEMultipart("alternative")
    msg["Subject"] = creds["subject"]
    msg["From"] = creds["from_addr"]
    msg["To"] = creds["to_addr"]
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=creds["host"])

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    plain = f"""
SMTP Test — Sent by smtp-tester
================================
Provider : {creds['preset_name']}
Server   : {creds['host']}:{creds['port']}
Encryption: {creds['encryption'].upper()}
Username : {creds['username']}
From     : {creds['from_addr']}
To       : {creds['to_addr']}
Sent at  : {now}

If you received this email, your SMTP configuration is working correctly.
"""

    html = f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"></head>
<body style="font-family: monospace; background: #0d1117; color: #c9d1d9; padding: 32px; max-width: 560px; margin: 0 auto;">
  <div style="border: 1px solid #30363d; border-radius: 8px; overflow: hidden;">
    <div style="background: #161b22; padding: 20px 24px; border-bottom: 1px solid #30363d;">
      <span style="font-size: 22px;">✅</span>
      <span style="font-size: 18px; font-weight: bold; margin-left: 10px; color: #58a6ff;">SMTP Test Passed</span>
    </div>
    <div style="padding: 24px;">
      <p style="color: #8b949e; font-size: 13px; margin-bottom: 20px;">
        Your SMTP credentials are working correctly. Here's a summary of the test:
      </p>
      <table style="width: 100%; border-collapse: collapse; font-size: 13px;">
        <tr><td style="padding: 6px 0; color: #8b949e; width: 120px;">Provider</td><td style="color: #c9d1d9;">{creds['preset_name']}</td></tr>
        <tr><td style="padding: 6px 0; color: #8b949e;">Server</td><td style="color: #c9d1d9;">{creds['host']}:{creds['port']}</td></tr>
        <tr><td style="padding: 6px 0; color: #8b949e;">Encryption</td><td style="color: #58a6ff; font-weight: bold;">{creds['encryption'].upper()}</td></tr>
        <tr><td style="padding: 6px 0; color: #8b949e;">Username</td><td style="color: #c9d1d9;">{creds['username']}</td></tr>
        <tr><td style="padding: 6px 0; color: #8b949e;">From</td><td style="color: #c9d1d9;">{creds['from_addr']}</td></tr>
        <tr><td style="padding: 6px 0; color: #8b949e;">To</td><td style="color: #c9d1d9;">{creds['to_addr']}</td></tr>
        <tr><td style="padding: 6px 0; color: #8b949e;">Sent at</td><td style="color: #c9d1d9;">{now}</td></tr>
      </table>
    </div>
    <div style="background: #161b22; padding: 12px 24px; border-top: 1px solid #30363d; color: #6e7681; font-size: 11px;">
      Sent via smtp-tester · github.com
    </div>
  </div>
</body>
</html>
"""

    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html, "html"))
    return msg


def run_smtp_test(creds: dict) -> SMTPTestResult:
    """
    Execute comprehensive SMTP server tests.

    Performs a series of tests including TCP connectivity, SMTP handshake,
    authentication, and email sending/receiving.

    Args:
        creds (dict): Credential configuration containing:
            - host: SMTP server hostname
            - port: SMTP port number
            - encryption: Encryption method (ssl/starttls/none)
            - username: SMTP username
            - password: SMTP password
            - from_addr: From email address
            - to_addr: To email address

    Returns:
        SMTPTestResult: Object containing all test results and status.

    Examples:
        >>> creds = {
        ...     "host": "smtp.gmail.com",
        ...     "port": 587,
        ...     "encryption": "starttls",
        ...     "username": "test@gmail.com",
        ...     "password": "app_password",
        ...     "from_addr": "test@gmail.com",
        ...     "to_addr": "recipient@example.com"
        ... }
        >>> result = run_smtp_test(creds)
        >>> print(result.success)
        True
    """
    result = SMTPTestResult()

    # Step 1: TCP connectivity test
    try:
        t0 = time.time()
        sock = socket.create_connection((creds["host"], creds["port"]), timeout=10)
        sock.close()
        tcp_ms = int((time.time() - t0) * 1000)
        result.add("TCP Connect", "ok", f"{creds['host']}:{creds['port']}  ({tcp_ms} ms)")
    except socket.gaierror as e:
        result.add("TCP Connect", "fail", f"DNS resolution failed: {e}")
        result.error = f"Cannot resolve host '{creds['host']}'"
        return result
    except (socket.timeout, ConnectionRefusedError, OSError) as e:
        result.add("TCP Connect", "fail", str(e))
        result.error = str(e)
        return result

    # Step 2: SMTP handshake, authentication, and email sending
    server = None
    t_start = time.time()

    try:
        context = ssl.create_default_context()

        if creds["encryption"] == "ssl":
            result.add("TLS Wrap", "ok", "Implicit SSL/TLS (port 465)")
            server = smtplib.SMTP_SSL(
                creds["host"], creds["port"], context=context, timeout=15
            )
        else:
            server = smtplib.SMTP(creds["host"], creds["port"], timeout=15)
            ehlo_code, ehlo_msg = server.ehlo()
            result.add("EHLO", "ok", f"Code {ehlo_code}")

            if creds["encryption"] == "starttls":
                code, msg = server.starttls(context=context)
                result.add("STARTTLS", "ok" if code == 220 else "warn", f"Code {code}")
                server.ehlo()  # re-greet after STARTTLS
            else:
                result.add("STARTTLS", "skip", "Encryption disabled (plaintext)")

        # Authentication
        try:
            server.login(creds["username"], creds["password"])
            result.add("Authentication", "ok", f"Logged in as {creds['username']}")
        except smtplib.SMTPAuthenticationError as e:
            error_msg = (
                e.smtp_error.decode() if isinstance(e.smtp_error, bytes) else str(e)
            )
            result.add("Authentication", "fail", f"Auth rejected: {error_msg}")
            result.error = (
                "Authentication failed. Check your username and password (or App Password)."
            )
            return result

        # Send email
        msg = build_email(creds)
        try:
            refused = server.sendmail(
                creds["from_addr"], [creds["to_addr"]], msg.as_string()
            )
            if refused:
                result.add("Send Email", "warn", f"Some recipients refused: {refused}")
            else:
                result.add("Send Email", "ok", f"→ {creds['to_addr']}")
        except smtplib.SMTPRecipientsRefused as e:
            result.add("Send Email", "fail", f"Recipient refused: {e}")
            result.error = str(e)
            return result
        except smtplib.SMTPSenderRefused as e:
            result.add("Send Email", "fail", f"Sender refused: {e}")
            result.error = str(e)
            return result

        result.latency_ms = int((time.time() - t_start) * 1000)
        result.success = True

    except smtplib.SMTPConnectError as e:
        result.add("SMTP Connect", "fail", str(e))
        result.error = str(e)
    except smtplib.SMTPException as e:
        result.add("SMTP Error", "fail", str(e))
        result.error = str(e)
    except ssl.SSLError as e:
        result.add("SSL/TLS", "fail", str(e))
        result.error = f"SSL error: {e}"
    except Exception as e:
        result.add("Unexpected Error", "fail", str(e))
        result.error = traceback.format_exc()
    finally:
        if server:
            try:
                server.quit()
            except Exception:
                pass

    return result
