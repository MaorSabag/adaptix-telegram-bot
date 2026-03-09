from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    telegram_token: str
    adaptix_base_url: str
    adaptix_user: str
    adaptix_pass: str
    allowed_user_ids: tuple[int, ...]


def _parse_allowed_user_ids(raw: str | None) -> tuple[int, ...]:
    if not raw:
        return ()
    ids: list[int] = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ids.append(int(part))
        except ValueError:
            continue
    return tuple(ids)


def load_env_file(env_file: str | None = None) -> Path | None:
    if not env_file:
        # Fall back to auto-discovery (.env in CWD and parents).
        load_dotenv(override=False)
        return None

    path = Path(env_file).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Env file not found: {path}")

    load_dotenv(dotenv_path=path, override=True)
    return path


def get_settings() -> Settings:
    return Settings(
        telegram_token=os.getenv("TELEGRAM_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN"),
        adaptix_base_url=os.getenv("ADAPTIX_BASE_URL", "https://your-teamserver:port"),
        adaptix_user=os.getenv("ADAPTIX_USER", "operator"),
        adaptix_pass=os.getenv("ADAPTIX_PASS", "password"),
        allowed_user_ids=_parse_allowed_user_ids(os.getenv("ALLOWED_USER_IDS")),
    )
