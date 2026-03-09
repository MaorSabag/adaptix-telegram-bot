from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .bot import create_application
from .config import get_settings, load_env_file


SERVICE_NAME = "adaptix_bot.service"


def _config_dir() -> Path:
    appdata = os.getenv("APPDATA")
    if appdata:
        return Path(appdata) / "adaptix_bot"
    return Path.home() / ".config" / "adaptix_bot"


def _config_file() -> Path:
    return _config_dir() / "config.json"


def _load_saved_env_path() -> str | None:
    cfg = _config_file()
    if not cfg.is_file():
        return None
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    env_path = data.get("env_file")
    return env_path if isinstance(env_path, str) and env_path else None


def _save_env_path(env_path: str) -> None:
    cfg_dir = _config_dir()
    cfg_dir.mkdir(parents=True, exist_ok=True)
    _config_file().write_text(json.dumps({"env_file": env_path}, indent=2), encoding="utf-8")


def _resolve_and_load_env(cli_env: str | None) -> str | None:
    env_path = cli_env or _load_saved_env_path()
    loaded = load_env_file(env_path)
    if cli_env and loaded is not None:
        _save_env_path(str(loaded))
        return str(loaded)
    return str(loaded) if loaded is not None else None


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="adaptix_bot", description="Adaptix Telegram Bot")
    parser.add_argument("--env", help="Path to .env file to load and remember")

    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("start", help="Start bot polling")
    subparsers.add_parser("env", help="Print remembered env file path")

    service_parser = subparsers.add_parser("service", help="Manage Linux systemd user service")
    service_subparsers = service_parser.add_subparsers(dest="service_command")
    service_subparsers.add_parser("install", help="Install and enable systemd user service")
    service_subparsers.add_parser("remove", help="Disable and remove systemd user service")
    service_subparsers.add_parser("start", help="Start systemd user service")
    service_subparsers.add_parser("stop", help="Stop systemd user service")
    service_subparsers.add_parser("status", help="Show systemd user service status")
    service_subparsers.add_parser("logs", help="Show recent service logs")

    return parser


def _cmd_start(env_arg: str | None) -> int:
    env_path = _resolve_and_load_env(env_arg)
    settings = get_settings()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    app = create_application(settings=settings)

    if env_path:
        logging.getLogger(__name__).info("Loaded env file: %s", env_path)
    logging.getLogger(__name__).info("Adaptix Telegram Bot starting")
    app.run_polling(drop_pending_updates=True)
    return 0


def _cmd_env(env_arg: str | None) -> int:
    if env_arg:
        loaded = load_env_file(env_arg)
        if loaded is None:
            raise SystemExit("Could not load env path.")
        _save_env_path(str(loaded))
        print(f"Saved env file: {loaded}")
        return 0

    saved = _load_saved_env_path()
    if saved:
        print(saved)
        return 0

    print("No remembered env file.")
    return 1


def _ensure_linux() -> None:
    if not sys.platform.startswith("linux"):
        raise SystemExit("Service management is supported on Linux only.")


def _run_systemctl_user(args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    cmd = ["systemctl", "--user", *args]
    return subprocess.run(cmd, check=check, text=True, capture_output=True)


def _service_unit_dir() -> Path:
    return Path.home() / ".config" / "systemd" / "user"


def _service_unit_path() -> Path:
    return _service_unit_dir() / SERVICE_NAME


def _resolve_cli_binary() -> str:
    exe = shutil.which("adaptix_bot")
    if exe:
        return str(Path(exe).resolve())
    return str(Path(sys.argv[0]).resolve())


def _build_service_unit() -> str:
    exec_path = _resolve_cli_binary()
    return "\n".join(
        [
            "[Unit]",
            "Description=Adaptix Telegram Bot",
            "After=network-online.target",
            "Wants=network-online.target",
            "",
            "[Service]",
            "Type=simple",
            f"ExecStart={exec_path} start",
            "Restart=on-failure",
            "RestartSec=5",
            "",
            "[Install]",
            "WantedBy=default.target",
            "",
        ]
    )


def _cmd_service_install() -> int:
    _ensure_linux()

    unit_dir = _service_unit_dir()
    unit_dir.mkdir(parents=True, exist_ok=True)
    unit_path = _service_unit_path()
    unit_path.write_text(_build_service_unit(), encoding="utf-8")

    _run_systemctl_user(["daemon-reload"])
    _run_systemctl_user(["enable", "--now", SERVICE_NAME])

    print(f"Installed and started: {unit_path}")
    return 0


def _cmd_service_remove() -> int:
    _ensure_linux()

    _run_systemctl_user(["disable", "--now", SERVICE_NAME], check=False)

    unit_path = _service_unit_path()
    if unit_path.exists():
        unit_path.unlink()

    _run_systemctl_user(["daemon-reload"], check=False)
    print("Removed service unit.")
    return 0


def _cmd_service_start() -> int:
    _ensure_linux()
    _run_systemctl_user(["start", SERVICE_NAME])
    print("Service started.")
    return 0


def _cmd_service_stop() -> int:
    _ensure_linux()
    _run_systemctl_user(["stop", SERVICE_NAME])
    print("Service stopped.")
    return 0


def _cmd_service_status() -> int:
    _ensure_linux()
    result = _run_systemctl_user(["status", SERVICE_NAME], check=False)
    print(result.stdout.strip() or result.stderr.strip())
    return 0 if result.returncode == 0 else 1


def _cmd_service_logs() -> int:
    _ensure_linux()
    cmd = ["journalctl", "--user", "-u", SERVICE_NAME, "-n", "100", "--no-pager"]
    result = subprocess.run(cmd, check=False, text=True, capture_output=True)
    print(result.stdout.strip() or result.stderr.strip())
    return 0 if result.returncode == 0 else 1


def _cmd_service(action: str | None) -> int:
    if action == "install":
        return _cmd_service_install()
    if action == "remove":
        return _cmd_service_remove()
    if action == "start":
        return _cmd_service_start()
    if action == "stop":
        return _cmd_service_stop()
    if action == "status":
        return _cmd_service_status()
    if action == "logs":
        return _cmd_service_logs()
    raise SystemExit("Choose a service action: install|remove|start|stop|status|logs")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "start":
            return _cmd_start(args.env)

        if args.command == "env":
            return _cmd_env(args.env)

        if args.command == "service":
            return _cmd_service(args.service_command)

        # Convenience mode: `adaptix_bot --env path` to save remembered env.
        if args.env:
            return _cmd_env(args.env)

        # Backward-compatible default: no subcommand means start bot.
        return _cmd_start(None)
    except FileNotFoundError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    raise SystemExit(main())
