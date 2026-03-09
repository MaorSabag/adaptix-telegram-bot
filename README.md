# Adaptix Telegram Bot

A modular Telegram bot for interacting with the Adaptix Teamserver Web API using inline menus.

## Project Structure

- `adaptix_telegram_bot/config.py`: environment and runtime settings
- `adaptix_telegram_bot/state.py`: in-memory session/cache/pending state
- `adaptix_telegram_bot/api.py`: Adaptix API client and authentication flow
- `adaptix_telegram_bot/handlers.py`: Telegram conversation handlers
- `adaptix_telegram_bot/bot.py`: application wiring and startup
- `adaptix_bot.py`: thin entrypoint

## Requirements

- Python 3.10+
- A Telegram bot token
- Reachable Adaptix teamserver API

Install dependencies (development mode):

```bash
pip install -r requirements.txt
```

For end users, prefer `pipx` (see below).

## Configuration

Create a `.env` file in the project root:

```env
TELEGRAM_TOKEN=123456:your-telegram-token
ADAPTIX_BASE_URL=https://your-teamserver:port
ADAPTIX_USER=operator
ADAPTIX_PASS=password
ALLOWED_USER_IDS=123456789,987654321
```

Notes:

- `ALLOWED_USER_IDS` is optional. If empty or unset, all users can use the bot.
- `ADAPTIX_BASE_URL` should include protocol and port.

## Run

```bash
python adaptix_bot.py
```

Then send `/start` to your bot in Telegram.

## Pipx Install and Commands

Install from local folder:

```bash
pipx install .
```

Set and remember env file path:

```bash
adaptix_bot --env C:\path\to\.env
```

Start bot using remembered env path:

```bash
adaptix_bot start
```

Start bot and update remembered env in one command:

```bash
adaptix_bot --env C:\path\to\.env start
```

Show currently remembered env path:

```bash
adaptix_bot env
```

Where env path is stored:

- Windows: `%APPDATA%\adaptix_bot\config.json`
- Linux/macOS: `~/.config/adaptix_bot/config.json`

## Background vs Service

Service is better than a plain background process for reliability.

- Recommended for production: run as a service so it auto-restarts and starts on boot.
- Quick testing: run foreground with `adaptix_bot start` in a terminal.

Windows options:

- Task Scheduler: easiest built-in option.
- NSSM + Windows Service: better supervision and restart behavior.

Linux options:

- `systemd` service is the best default.

## Linux Service Support (Built In)

The CLI now includes Linux-only systemd user service management.

Important:

- Set env path first so the service can load config:
	- `adaptix_bot --env /absolute/path/to/.env`

Install and start service:

```bash
adaptix_bot service install
```

Control service:

```bash
adaptix_bot service start
adaptix_bot service stop
adaptix_bot service status
adaptix_bot service logs
adaptix_bot service remove
```

Service unit path:

- `~/.config/systemd/user/adaptix_bot.service`

Notes:

- This is a user service (`systemctl --user`), so no root is required.
- For autostart without interactive login, enable linger:
	- `loginctl enable-linger $USER`

## Features

- Send operator chat messages
- List agents
- List tasks per agent
- Execute command on selected agent
- List downloads and sync a selected file
- List, add, edit, and remove credentials
- Re-login on demand

## Security and Best Practices

- Keep `.env` local and never commit credentials.
- Restrict bot access with `ALLOWED_USER_IDS` in production.
- Use HTTPS for `ADAPTIX_BASE_URL`.
- Review server certificate handling: current API calls use `ssl=False` for compatibility and should be hardened for production.

## Good Next Additions

1. Add TLS verification options (`ADAPTIX_VERIFY_TLS=true/false`, custom CA path).
2. Add structured logging to file with rotation.
3. Add health command and status endpoint-style diagnostics (auth/API reachability check).
4. Add retry/backoff for transient API failures.
5. Add unit tests for handlers and API client wrappers.

## Project Tree

```text
.
|-- adaptix_bot.py
|-- adaptix_telegram_bot/
|   |-- __init__.py
|   |-- __main__.py
|   |-- api.py
|   |-- bot.py
|   |-- cli.py
|   |-- config.py
|   |-- handlers.py
|   |-- state.py
|   `-- utils.py
|-- pyproject.toml
|-- requirements.txt
|-- .gitignore
`-- README.md
```
