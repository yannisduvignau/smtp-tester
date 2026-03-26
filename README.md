# smtp-tester — Battle-test any SMTP server in seconds

[![CI](https://github.com/yannisduvignau/smtp-tester/workflows/CI/badge.svg)](https://github.com/yannisduvignau/smtp-tester/actions)
[![codecov](https://codecov.io/gh/yannisduvignau/smtp-tester/branch/main/graph/badge.svg)](https://codecov.io/gh/yannisduvignau/smtp-tester)
[![PyPI version](https://badge.fury.io/py/smtp-tester.svg)](https://badge.fury.io/py/smtp-tester)
[![Python versions](https://img.shields.io/pypi/pyversions/smtp-tester.svg)](https://pypi.org/project/smtp-tester/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A lightweight, professional-grade console tool to verify SMTP connectivity, authentication, and email sending capabilities for any SMTP server.

```
 ███████╗███╗   ███╗████████╗██████╗     ████████╗███████╗███████╗████████╗
 ██╔════╝████╗ ████║╚══██╔══╝██╔══██╗    ╚══██╔══╝██╔════╝██╔════╝╚══██╔══╝
 ███████╗██╔████╔██║   ██║   ██████╔╝       ██║   █████╗  ███████╗   ██║   
 ╚════██║██║╚██╔╝██║   ██║   ██╔═══╝        ██║   ██╔══╝  ╚════██║   ██║   
 ███████║██║ ╚═╝ ██║   ██║   ██║            ██║   ███████╗███████║   ██║   
 ╚══════╝╚═╝     ╚═╝   ╚═╝   ╚═╝            ╚═╝   ╚══════╝╚══════╝   ╚═╝   
```

---

## ✨ Features

- 🎯 **12+ Provider Presets** — Gmail, Outlook, Office 365, Yahoo, SendGrid, Mailgun, Amazon SES, Postmark, Mailjet, Zoho, iCloud, and more
- ⚡ **Comprehensive Testing** — TCP connectivity, DNS resolution, SMTP handshake, authentication, and email delivery
- 🎨 **Beautiful CLI** — Rich terminal UI with color-coded output, tables, and progress indicators
- 🔒 **Security First** — Password masking, secure SSL/TLS connections, no credential storage
- 📊 **Detailed Results** — Step-by-step validation with latency measurements
- 🐍 **Modern Python** — Type hints, modular architecture, comprehensive documentation
- 🚀 **CI/CD Ready** — Perfect for automated testing and monitoring

---

## 📋 Supported Providers

| Provider | Authentication | Ports | Notes |
|----------|----------------|-------|-------|
| **Gmail** 📧 | App Password | 465, 587 | Requires 2FA enabled |
| **Outlook / Hotmail** 📨 | Email + Password | 587 | Use full email as username |
| **Office 365** 🏢 | Email + Password | 587 | Modern Auth supported |
| **Yahoo Mail** 📩 | App Password | 465, 587 | Generate from Account Security |
| **SendGrid** 🚀 | API Key | 465, 587 | Username is always 'apikey' |
| **Mailgun** 🔫 | Domain Password | 465, 587 | Use domain SMTP credentials |
| **Amazon SES** ☁️ | SMTP Credentials | 465, 587 | IAM SMTP credentials required |
| **Postmark** 📮 | Server API Token | 465, 587 | Same token for user and pass |
| **Mailjet** ✈️ | API Key + Secret | 465, 587 | API Key as username |
| **Zoho Mail** 🔵 | App-Specific Password | 465, 587 | If 2FA enabled |
| **iCloud Mail** 🍎 | App-Specific Password | 587 | Generate from appleid.apple.com |
| **Custom SMTP** ⚙️ | Various | Configurable | Any SMTP-compatible server |

---

## 🚀 Installation

### From PyPI (Recommended)

```bash
pip install smtp-tester
```

### From Source

```bash
git clone https://github.com/yannisduvignau/smtp-tester.git
cd smtp-tester
pip install -e .
```

### Development Installation

```bash
git clone https://github.com/yannisduvignau/smtp-tester.git
cd smtp-tester
make install-dev
# or
pip install -e ".[dev]"
```

---

## 📖 Usage

### Interactive Mode (Default)

The easiest way to use smtp-tester — just run it and follow the prompts:

```bash
smtp-tester
```

![Interactive Mode Demo](https://via.placeholder.com/800x400/0d1117/58a6ff?text=Interactive+Mode+Demo)

### Quick Start with Presets

Jump straight to a specific provider:

```bash
# Gmail
smtp-tester --preset gmail

# SendGrid
smtp-tester --preset sendgrid

# Outlook
smtp-tester --preset outlook

# Custom SMTP
smtp-tester --preset custom
```

### List All Available Presets

```bash
smtp-tester --list-presets
```

### 🆕 JSON Output Mode

Perfect for automation, CI/CD, and programmatic consumption:

```bash
# Single test with JSON output
smtp-tester --preset gmail --json

# Save to file
smtp-tester --preset gmail --json > result.json

# Parse with jq
smtp-tester --preset gmail --json | jq '.success'

# Use in CI/CD
if smtp-tester --preset gmail --json | jq -e '.success' > /dev/null; then
    echo "✓ SMTP test passed"
    exit 0
else
    echo "✗ SMTP test failed"
    exit 1
fi
```

### 🆕 Batch Testing

Test multiple SMTP servers from a configuration file:

```bash
# Run batch tests from YAML
smtp-tester --batch servers.yaml

# Run batch tests from JSON
smtp-tester --batch servers.json

# Stop on first failure
smtp-tester --batch servers.yaml --fail-fast

# Batch test with JSON output for CI/CD
smtp-tester --batch servers.yaml --json > results.json
```

**Example batch configuration (YAML):**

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

  - name: "SendGrid Backup"
    preset: sendgrid
    host: smtp.sendgrid.net
    port: 587
    encryption: starttls
    username: apikey
    password: YOUR_API_KEY
    from_addr: noreply@yourdomain.com
    to_addr: test@example.com
```

See [`examples/`](examples/) directory for more configuration examples.

---

## 🔍 What It Tests

smtp-tester performs **7 comprehensive checks**:

| Step | Test | What it validates |
|------|------|-------------------|
| 1 | **TCP Connect** | DNS resolution and network connectivity |
| 2 | **EHLO** | SMTP server handshake |
| 3 | **TLS/SSL** | Secure connection establishment (if enabled) |
| 4 | **STARTTLS** | Opportunistic TLS upgrade (port 587) |
| 5 | **Authentication** | Username and password validation |
| 6 | **Send Email** | Actual email delivery capability |
| 7 | **Latency** | Round-trip performance measurement |

---

## 📊 Example Output

```
 ███████╗███╗   ███╗████████╗██████╗     ████████╗███████╗███████╗████████╗
 ██╔════╝████╗ ████║╚══██╔══╝██╔══██╗    ╚══██╔══╝██╔════╝██╔════╝╚══██╔══╝
 ███████╗██╔████╔██║   ██║   ██████╔╝       ██║   █████╗  ███████╗   ██║   
 ╚════██║██║╚██╔╝██║   ██║   ██╔═══╝        ██║   ██╔══╝  ╚════██║   ██║   
 ███████║██║ ╚═╝ ██║   ██║   ██║            ██║   ███████╗███████║   ██║   
 ╚══════╝╚═╝     ╚═╝   ╚═╝   ╚═╝            ╚═╝   ╚══════╝╚══════╝   ╚═╝   

                Battle-test any SMTP server in seconds  •  v1.0.0

┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Key        ┃ Provider             ┃ Host                           ┃  TLS Port  ┃  SSL Port  ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ gmail      │ 📧  Gmail            │ smtp.gmail.com                 │    587     │    465     │
│ outlook    │ 📨  Outlook/Hotmail  │ smtp-mail.outlook.com          │    587     │     —      │
│ sendgrid   │ 🚀  SendGrid         │ smtp.sendgrid.net              │    587     │    465     │
└────────────┴──────────────────────┴────────────────────────────────┴────────────┴────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ Test Results ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ✓ TCP Connect         smtp.gmail.com:587  (45 ms)
  ✓ EHLO                Code 250
  ✓ STARTTLS            Code 220
  ✓ Authentication      Logged in as test@gmail.com
  ✓ Send Email          → recipient@example.com

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                              Success                                   ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
  ✓ ALL CHECKS PASSED

  Test email delivered to recipient@example.com
  Round-trip latency: 1247 ms

  Server   : smtp.gmail.com:587
  Encryption: STARTTLS
  Auth user : test@gmail.com
```

---

## 🛠️ Development

### Project Structure

```
smtp-tester/
├── src/smtp_tester/       # Source code
│   ├── __init__.py       # Package initialization
│   ├── cli.py            # CLI entry point
│   ├── client.py         # SMTP testing logic
│   ├── providers.py      # Provider presets
│   └── ui.py             # Terminal UI utilities
├── tests/                # Test suite
│   ├── __init__.py
│   ├── test_client.py
│   ├── test_providers.py
│   └── test_ui.py
├── examples/             # Example configurations
├── .github/workflows/    # CI/CD pipelines
├── pyproject.toml        # Modern Python packaging
├── Makefile              # Common tasks
└── README.md             # This file
```

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific test file
pytest tests/test_providers.py

# Run specific test
pytest tests/test_client.py::test_build_email
```

### Code Quality

```bash
# Format code
make format

# Check formatting
make format-check

# Run linters
make lint

# Run all quality checks
make format lint test
```

### Building

```bash
# Build distribution packages
make build

# Publish to PyPI (requires credentials)
make publish

# Publish to TestPyPI
make publish-test
```

---

## 🐳 Docker

Build and run smtp-tester in a container:

```bash
# Build image
make docker-build

# Run interactively
make docker-run

# Or use docker directly
docker build -t smtp-tester .
docker run -it --rm smtp-tester --preset gmail
```

---

## 🤝 Contributing

Contributions are welcome! Please see [`CONTRIBUTING.md`](CONTRIBUTING.md) for details.

### Quick Start for Contributors

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `make test`
5. Format code: `make format`
6. Commit: `git commit -m 'Add amazing feature'`
7. Push: `git push origin feature/amazing-feature`
8. Open a Pull Request

---

## 📝 CLI Reference

```
usage: smtp-tester [-h] [--version] [--preset PRESET] [--list-presets]

optional arguments:
  -h, --help         Show this help message and exit
  --version          Show program's version number and exit
  --preset PRESET    Pre-select a provider preset
  --list-presets     List all available provider presets and exit

Presets:
  gmail, outlook, office365, yahoo, sendgrid, mailgun, ses, 
  postmark, mailjet, zoho, icloud, custom

Examples:
  smtp-tester                         # Interactive mode
  smtp-tester --preset gmail          # Use Gmail preset
  smtp-tester --list-presets          # Show all presets
```

---

## 📚 Python API

Use smtp-tester programmatically in your Python code:

```python
from smtp_tester import run_smtp_test
from smtp_tester.providers import get_provider

# Get provider configuration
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
    for label, status, detail in result.steps:
        print(f"{status.upper()}: {label} - {detail}")
else:
    print(f"✗ Test failed: {result.error}")
```

---

## ⚠️ Security Notes

- **Passwords are never logged or stored** — All sensitive data stays in memory only
- **Credentials are masked in output** — Only partial credentials shown in UI
- **Secure connections by default** — SSL/TLS encryption for all supported providers
- **App Passwords recommended** — Use provider-specific app passwords when available

---

## 📄 License

This project is licensed under the MIT License - see the [`LICENSE`](LICENSE) file for details.

---

## 👤 Author

**Yannis Duvignau**
- Email: yduvignau@snapp.fr
- GitHub: [@yannisduvignau](https://github.com/yannisduvignau)

---

## 🙏 Acknowledgments

- Built with [Rich](https://github.com/Textualize/rich) — Beautiful terminal formatting
- Inspired by the need for quick, reliable SMTP testing
- Thanks to all contributors who help improve this tool

---

## 📈 Roadmap

- [x] JSON output mode for programmatic parsing
- [x] Batch testing for multiple servers
- [ ] Add support for OAuth2 authentication
- [ ] Configuration file support (save/load single configs)
- [ ] Extended diagnostics and troubleshooting
- [ ] Environment variable support
- [ ] GitHub Action for CI/CD integration
- [ ] Docker Hub image publishing
- [ ] HTML/PDF report generation

---

## 🐛 Known Issues & Troubleshooting

### Gmail: "Username and Password not accepted"

- Ensure 2FA is enabled on your Google account
- Generate an App Password from [Google Account Security](https://myaccount.google.com/security)
- Use the 16-character app password (without spaces)

### Outlook: "Authentication failed"

- Use your full email address as the username
- Some accounts may require OAuth2 authentication

### SendGrid: "Authentication failed"

- Username must be exactly `apikey` (not your actual username)
- Password is your SendGrid API key

### SSL/TLS Errors

- Try different encryption methods (ssl/starttls/none)
- Check if your firewall blocks SMTP ports (25, 465, 587)
- Verify your system's SSL certificates are up to date

---

<div align="center">
  <strong>Made with ❤️ for developers and system administrators</strong>
  <br><br>
  <a href="https://github.com/yannisduvignau/smtp-tester/stargazers">⭐ Star this project</a>
  •
  <a href="https://github.com/yannisduvignau/smtp-tester/issues">🐛 Report a bug</a>
  •
  <a href="https://github.com/yannisduvignau/smtp-tester/issues">💡 Request a feature</a>
</div>
