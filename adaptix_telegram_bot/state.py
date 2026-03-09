from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


(
    MAIN_MENU,
    CHAT_SEND_MSG,
    TASK_PICK_AGENT,
    TASK_LIST_LIMIT,
    EXEC_PICK_AGENT,
    EXEC_CMDLINE,
    DOWNLOAD_PICK_FILE,
    CREDS_ADD_USERNAME,
    CREDS_ADD_PASSWORD,
    CREDS_ADD_REALM,
    CREDS_ADD_TYPE,
    CREDS_ADD_TAG,
    CREDS_ADD_STORAGE,
    CREDS_ADD_HOST,
    CREDS_PICK_EDIT,
    CREDS_EDIT_FIELD,
    CREDS_EDIT_VALUE,
    CREDS_PICK_REMOVE,
) = range(18)


@dataclass
class BotState:
    sessions: dict[int, dict[str, str]] = field(default_factory=dict)
    pending: dict[int, dict[str, Any]] = field(default_factory=dict)
    cache: dict[int, dict[str, Any]] = field(default_factory=dict)
