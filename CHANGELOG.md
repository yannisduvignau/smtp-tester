# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-03-26

### Added

- **JSON Output Mode** - Output test results in JSON format for automation and CI/CD integration
  - Use `--json` flag for machine-readable output
  - Supports both single and batch test results
  - Perfect for parsing with jq or integration with other tools
- **Batch Testing** - Test multiple SMTP configurations from a single file
  - Support for YAML and JSON configuration files
  - `--batch` flag to run tests from config file
  - `--fail-fast` option to stop on first failure
  - Batch summary with pass/fail statistics
  - Example configurations in `examples/` directory
- New modules:
  - `formatter.py` - Output formatting utilities (JSON, plain text)
  - `batch.py` - Batch testing functionality
- Comprehensive test suite for new features
- Example batch configuration files (YAML and JSON)
- Updated documentation with new feature examples

### Changed

- CLI now supports `--json` and `--batch` arguments
- Updated [`__init__.py`](smtp-tester/src/smtp_tester/__init__.py) to export new functionality
- Enhanced examples with batch testing and JSON output usage

### Dependencies

- Added `pyyaml>=6.0.0` for YAML configuration support

## [1.0.0] - 2026-03-26

### Added

- Complete refactoring to professional package structure
- Modern Python packaging with `pyproject.toml`
- Modular architecture with separate modules:
  - `cli.py` - Command-line interface
  - `client.py` - SMTP testing logic and email building
  - `providers.py` - Provider preset definitions
  - `ui.py` - Terminal UI utilities with Rich
- Comprehensive documentation:
  - Professional README with badges and examples
  - CONTRIBUTING.md with contributor guidelines
  - CHANGELOG.md for version tracking
- Development tools:
  - Pre-commit hooks for code quality
  - Makefile for common development tasks
  - Docker support with multi-stage builds
  - GitHub Actions CI/CD pipeline (ready)
- Type hints throughout codebase
- Detailed docstrings following Google style
- Support for 12+ SMTP providers:
  - Gmail, Outlook, Office 365, Yahoo
  - SendGrid, Mailgun, Amazon SES
  - Postmark, Mailjet, Zoho, iCloud
  - Custom SMTP servers
- Comprehensive testing:
  - TCP connectivity check
  - SMTP handshake validation
  - Authentication testing
  - Email sending verification
  - Latency measurement
- Security features:
  - Password masking in output
  - SSL/TLS encryption support
  - No credential storage
- Beautiful CLI with Rich:
  - Color-coded output
  - Interactive preset selection
  - Progress indicators
  - Formatted tables and panels

### Changed

- Migrated from single-file `smtp_tester.py` to modular package structure
- Improved code organization and maintainability
- Enhanced error handling and user feedback
- Better separation of concerns
- Updated command-line interface to use `smtp-tester` command

### Fixed

- Code style consistency with black and isort
- Type checking compatibility
- POSIX compliance (all files end with newline)

## [0.1.0] - Previous Version

### Added

- Initial release as single-file script (`smtp_tester.py`)
- Basic SMTP testing functionality
- Interactive mode with provider presets
- Support for major SMTP providers
- Rich terminal UI
- Basic authentication and email sending tests
