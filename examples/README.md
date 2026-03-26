# smtp-tester Examples

This directory contains example usage and configurations for smtp-tester.

## Quick Start Examples

### Interactive Mode

Run smtp-tester and follow the prompts:

```bash
smtp-tester
```

### Using Presets

Test Gmail SMTP (requires App Password):

```bash
smtp-tester --preset gmail
```

Test SendGrid:

```bash
smtp-tester --preset sendgrid
```

Test Outlook:

```bash
smtp-tester --preset outlook
```

### List Available Presets

```bash
smtp-tester --list-presets
```

## 🆕 JSON Output Mode

Output results in JSON format for automation and programmatic parsing:

```bash
# Single test with JSON output
smtp-tester --preset gmail --json > result.json

# Parse with jq
smtp-tester --preset gmail --json | jq '.success'

# Use in scripts
if smtp-tester --preset gmail --json | jq -e '.success' > /dev/null; then
    echo "SMTP test passed"
else
    echo "SMTP test failed"
fi
```

### JSON Output Structure

```json
{
  "timestamp": "2026-03-26T15:30:45.123456",
  "success": true,
  "provider": "Gmail",
  "connection": {
    "host": "smtp.gmail.com",
    "port": 587,
    "encryption": "starttls"
  },
  "authentication": {
    "username": "test@gmail.com"
  },
  "email": {
    "from": "test@gmail.com",
    "to": "recipient@example.com",
    "subject": "[Test] SMTP verification"
  },
  "latency_ms": 1247,
  "steps": [
    {
      "label": "TCP Connect",
      "status": "ok",
      "detail": "smtp.gmail.com:587 (45 ms)"
    },
    {
      "label": "Authentication",
      "status": "ok",
      "detail": "Logged in as test@gmail.com"
    }
  ],
  "error": null
}
```

## 🆕 Batch Testing

Test multiple SMTP configurations from a single file:

```bash
# Run batch tests from YAML
smtp-tester --batch examples/batch-gmail-sendgrid.yaml

# Run batch tests from JSON
smtp-tester --batch examples/batch-test.json

# Stop on first failure
smtp-tester --batch servers.yaml --fail-fast

# Batch test with JSON output
smtp-tester --batch servers.yaml --json > batch-results.json
```

### Batch Configuration Format (YAML)

See [`batch-gmail-sendgrid.yaml`](batch-gmail-sendgrid.yaml) for a complete example:

```yaml
servers:
  - name: "Gmail Production"
    preset: gmail
    host: smtp.gmail.com
    port: 587
    encryption: starttls
    username: your-email@gmail.com
    password: your-app-password
    from_addr: your-email@gmail.com
    to_addr: test@example.com
    subject: "[Test] Gmail SMTP Check"

  - name: "SendGrid API"
    preset: sendgrid
    host: smtp.sendgrid.net
    port: 587
    encryption: starttls
    username: apikey
    password: YOUR_SENDGRID_API_KEY
    from_addr: verified-sender@yourdomain.com
    to_addr: test@example.com
```

### Batch Configuration Format (JSON)

See [`batch-test.json`](batch-test.json) for a complete example.

### Batch JSON Output Structure

```json
{
  "timestamp": "2026-03-26T15:30:45.123456",
  "summary": {
    "total": 3,
    "passed": 2,
    "failed": 1,
    "pass_rate": 66.67
  },
  "results": [
    {
      "name": "Gmail Production",
      "success": true,
      "provider": "Gmail",
      "host": "smtp.gmail.com",
      "port": 587,
      "encryption": "starttls",
      "latency_ms": 1247,
      "error": null,
      "steps": [...]
    }
  ]
}
```

## Programmatic Usage

### Example: Testing Gmail SMTP

```python
from smtp_tester import run_smtp_test
from smtp_tester.providers import get_provider

# Get Gmail preset
provider = get_provider("gmail")

# Configure credentials
creds = {
    "host": "smtp.gmail.com",
    "port": 587,
    "encryption": "starttls",
    "username": "your-email@gmail.com",
    "password": "your-app-password",
    "from_addr": "your-email@gmail.com",
    "to_addr": "recipient@example.com",
    "subject": "[Test] SMTP verification",
    "preset_name": "Gmail"
}

# Run tests
result = run_smtp_test(creds)

# Check results
if result.success:
    print(f"✓ All checks passed! Latency: {result.latency_ms}ms")
else:
    print(f"✗ Test failed: {result.error}")
```

### Example: Testing SendGrid

```python
from smtp_tester import run_smtp_test

creds = {
    "host": "smtp.sendgrid.net",
    "port": 587,
    "encryption": "starttls",
    "username": "apikey",  # Always "apikey" for SendGrid
    "password": "YOUR_SENDGRID_API_KEY",
    "from_addr": "verified-sender@yourdomain.com",
    "to_addr": "recipient@example.com",
    "subject": "[Test] SendGrid SMTP",
    "preset_name": "SendGrid"
}

result = run_smtp_test(creds)
print(f"Success: {result.success}")
```

### Example: Custom SMTP Server

```python
from smtp_tester import run_smtp_test

creds = {
    "host": "mail.yourdomain.com",
    "port": 465,
    "encryption": "ssl",
    "username": "user@yourdomain.com",
    "password": "your-password",
    "from_addr": "user@yourdomain.com",
    "to_addr": "test@example.com",
    "subject": "SMTP Test",
    "preset_name": "Custom SMTP"
}

result = run_smtp_test(creds)

# Print detailed results
for label, status, detail in result.steps:
    print(f"[{status.upper()}] {label}: {detail}")
```

## Common Scenarios

### Testing with Different Encryption Methods

```bash
# SSL (port 465)
smtp-tester --preset gmail  # Then select port 465 and SSL

# STARTTLS (port 587)
smtp-tester --preset gmail  # Then select port 587 and STARTTLS

# No encryption (not recommended)
smtp-tester --preset custom  # Then select "none" for encryption
```

### Troubleshooting

If you encounter issues:

1. **Gmail "Authentication failed"**
   - Enable 2FA on your Google account
   - Generate an App Password from [Google Account Security](https://myaccount.google.com/security)
   - Use the 16-character app password (without spaces)

2. **SSL/TLS errors**
   - Try different ports (25, 465, 587, 2525)
   - Switch between SSL and STARTTLS encryption
   - Check firewall settings

3. **Connection timeout**
   - Verify the hostname is correct
   - Check if firewall blocks SMTP ports
   - Test with: `telnet smtp.example.com 587`

## Docker Usage

### Build and run with Docker:

```bash
# Build image
docker build -t smtp-tester .

# Run interactively
docker run -it --rm smtp-tester

# Run with specific preset
docker run -it --rm smtp-tester --preset gmail

# List presets
docker run --rm smtp-tester --list-presets
```

## CI/CD Integration

### GitLab CI Example

```yaml
test-smtp:
  stage: test
  image: python:3.11
  script:
    - pip install smtp-tester
    - smtp-tester --preset custom  # Configure via environment variables
  only:
    - main
```

### GitHub Actions Example

```yaml
name: Test SMTP

on: [push]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install smtp-tester
      - run: smtp-tester --list-presets
```

## Tips

- Always use app-specific passwords when 2FA is enabled
- Test with both SSL (port 465) and STARTTLS (port 587)
- For production, use environment variables for credentials
- Check provider documentation for specific requirements
