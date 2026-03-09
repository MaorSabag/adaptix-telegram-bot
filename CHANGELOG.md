# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-03-09

### Added
- Telegram bot interface for Adaptix C2 Teamserver
- Agent management and listing
- Command execution on agents
- Task listing with pagination
- Download file management and sync
- Credential management (add, edit, remove, list)
- Operator chat message sending
- User access control via ALLOWED_USER_IDS
- CLI with `pipx` support for easy installation
- Environment configuration persistence
- Linux systemd service integration
- Session state management
- Inline keyboard menu navigation

### Security
- SSL/TLS support for API connections
- User ID-based access restriction
- Environment-based credential management