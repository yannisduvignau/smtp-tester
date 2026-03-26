"""
SMTP provider presets and configurations.

This module contains predefined configurations for popular SMTP providers
including Gmail, Outlook, Yahoo, SendGrid, and others.
"""

# Provider preset definitions
PRESETS = {
    "gmail": {
        "name": "Gmail",
        "host": "smtp.gmail.com",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Use an App Password (not your Gmail password). Enable 2FA first.",
        "doc": "https://support.google.com/accounts/answer/185833",
        "color": "red",
        "icon": "📧",
        "cli_name": "gmail",
    },
    "outlook": {
        "name": "Outlook / Hotmail",
        "host": "smtp-mail.outlook.com",
        "port_ssl": None,
        "port_tls": 587,
        "note": "Use your full email address as username.",
        "doc": "https://support.microsoft.com/en-us/office/pop-imap-and-smtp-settings",
        "color": "blue",
        "icon": "📨",
        "cli_name": "outlook",
    },
    "office365": {
        "name": "Office 365",
        "host": "smtp.office365.com",
        "port_ssl": None,
        "port_tls": 587,
        "note": "Use your full email address. Modern Auth may require OAuth.",
        "doc": "https://learn.microsoft.com/en-us/exchange/mail-flow-best-practices/how-to-set-up-a-multifunction-device-or-application-to-send-email",
        "color": "blue",
        "icon": "🏢",
        "cli_name": "office365",
    },
    "yahoo": {
        "name": "Yahoo Mail",
        "host": "smtp.mail.yahoo.com",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Use an App Password from Account Security settings.",
        "doc": "https://help.yahoo.com/kb/generate-third-party-passwords-sln15241.html",
        "color": "magenta",
        "icon": "📩",
        "cli_name": "yahoo",
    },
    "sendgrid": {
        "name": "SendGrid",
        "host": "smtp.sendgrid.net",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Username is always 'apikey'. Password is your API key.",
        "doc": "https://docs.sendgrid.com/for-developers/sending-email/integrating-with-the-smtp-api",
        "color": "cyan",
        "icon": "🚀",
        "cli_name": "sendgrid",
    },
    "mailgun": {
        "name": "Mailgun",
        "host": "smtp.mailgun.org",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Username: postmaster@yourdomain.mailgun.org. Password: domain SMTP password.",
        "doc": "https://documentation.mailgun.com/en/latest/user_manual.html#smtp-relay",
        "color": "yellow",
        "icon": "🔫",
        "cli_name": "mailgun",
    },
    "ses": {
        "name": "Amazon SES",
        "host": "email-smtp.us-east-1.amazonaws.com",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Use SMTP credentials from IAM (not AWS access keys). Adjust region in host.",
        "doc": "https://docs.aws.amazon.com/ses/latest/dg/smtp-credentials.html",
        "color": "bright_yellow",
        "icon": "☁️",
        "cli_name": "ses",
    },
    "postmark": {
        "name": "Postmark",
        "host": "smtp.postmarkapp.com",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Username and password are your Server API Token.",
        "doc": "https://postmarkapp.com/developer/user-guide/sending-email/sending-with-smtp",
        "color": "bright_red",
        "icon": "📮",
        "cli_name": "postmark",
    },
    "mailjet": {
        "name": "Mailjet",
        "host": "in-v3.mailjet.com",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Use your API Key as username and Secret Key as password.",
        "doc": "https://dev.mailjet.com/email/guides/",
        "color": "green",
        "icon": "✈️",
        "cli_name": "mailjet",
    },
    "zoho": {
        "name": "Zoho Mail",
        "host": "smtp.zoho.com",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Use your full Zoho email address. App-specific password if 2FA enabled.",
        "doc": "https://www.zoho.com/mail/help/zoho-smtp.html",
        "color": "bright_cyan",
        "icon": "🔵",
        "cli_name": "zoho",
    },
    "icloud": {
        "name": "iCloud Mail",
        "host": "smtp.mail.me.com",
        "port_ssl": None,
        "port_tls": 587,
        "note": "Use an app-specific password from appleid.apple.com.",
        "doc": "https://support.apple.com/en-us/102525",
        "color": "white",
        "icon": "🍎",
        "cli_name": "icloud",
    },
    "custom": {
        "name": "Custom SMTP",
        "host": "",
        "port_ssl": 465,
        "port_tls": 587,
        "note": "Enter your own SMTP server details.",
        "doc": "",
        "color": "bright_white",
        "icon": "⚙️",
        "cli_name": "custom",
    },
}

# CLI name mapping for command-line preset selection
PROVIDER_CLI_MAP = {
    "gmail": "gmail",
    "outlook": "outlook",
    "office365": "office365",
    "yahoo": "yahoo",
    "sendgrid": "sendgrid",
    "mailgun": "mailgun",
    "ses": "ses",
    "postmark": "postmark",
    "mailjet": "mailjet",
    "zoho": "zoho",
    "icloud": "icloud",
    "custom": "custom",
}


def get_provider(key: str) -> dict:
    """
    Get provider configuration by key or CLI name.

    Args:
        key (str): Provider key (e.g., 'gmail', 'outlook') or CLI name.

    Returns:
        dict: Provider configuration dictionary.

    Raises:
        KeyError: If provider key is not found.

    Examples:
        >>> provider = get_provider("gmail")
        >>> print(provider["name"])
        Gmail
    """
    return PRESETS.get(key, PRESETS.get(PROVIDER_CLI_MAP.get(key)))


def list_providers() -> list:
    """
    Get list of all available providers.

    Returns:
        list: List of provider keys (excluding 'custom').

    Examples:
        >>> providers = list_providers()
        >>> 'gmail' in providers
        True
    """
    return [k for k in PRESETS.keys() if k != "custom"]
