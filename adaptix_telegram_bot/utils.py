from __future__ import annotations

from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def fmt_ts(ts: object) -> str:
    if not ts:
        return "-"
    try:
        return datetime.utcfromtimestamp(int(ts)).strftime("%Y-%m-%d %H:%M UTC")
    except (ValueError, TypeError, OverflowError):
        return str(ts)


def chunks(text: str, size: int = 4000) -> list[str]:
    return [text[i : i + size] for i in range(0, len(text), size)]


def html_safe_chunks(text: str, size: int = 4000) -> list[str]:
    # Split on line boundaries so HTML tags created per line stay intact.
    lines = text.splitlines(keepends=True)
    parts: list[str] = []
    current = ""

    for line in lines:
        if len(line) > size:
            if current:
                parts.append(current)
                current = ""
            parts.extend(chunks(line, size))
            continue

        if len(current) + len(line) > size:
            if current:
                parts.append(current)
            current = line
        else:
            current += line

    if current:
        parts.append(current)

    return parts


async def send_long(msg_or_update, text: str, parse_mode: str | None = None, reply_markup=None) -> None:
    if not text:
        parts = [""]
    elif parse_mode == "HTML":
        parts = html_safe_chunks(text)
    else:
        parts = chunks(text)

    for idx, part in enumerate(parts):
        kb = reply_markup if idx == len(parts) - 1 else None
        kwargs = {"reply_markup": kb}
        if parse_mode:
            kwargs["parse_mode"] = parse_mode
        if hasattr(msg_or_update, "reply_text"):
            await msg_or_update.reply_text(part, **kwargs)
        else:
            await msg_or_update.message.reply_text(part, **kwargs)


def agent_label(agent: dict) -> str:
    os_map = {0: "❓", 1: "🪟", 2: "🐧", 3: "🍎"}
    icon = os_map.get(agent.get("a_os", 0), "❓")
    elevated = "👑" if agent.get("a_elevated") else ""
    user = agent.get("a_username", "?")
    imp = agent.get("a_impersonated", "")
    user_str = f"{user} → {imp}" if imp else user
    return f"{icon}{elevated} {agent.get('a_computer', '?')} ({user_str})"


def make_agent_kb(agents: list[dict], callback_prefix: str, extra_rows: list | None = None) -> InlineKeyboardMarkup:
    rows = []
    for agent in agents:
        label = agent_label(agent)[:60]
        rows.append([InlineKeyboardButton(label, callback_data=f"{callback_prefix}{agent['a_id']}")])
    if extra_rows:
        rows.extend(extra_rows)
    rows.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(rows)


def make_list_kb(items: list[dict], label_fn, id_fn, callback_prefix: str) -> InlineKeyboardMarkup:
    rows = []
    for item in items:
        label = label_fn(item)[:60]
        rows.append([InlineKeyboardButton(label, callback_data=f"{callback_prefix}{id_fn(item)}")])
    rows.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(rows)


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("💬  Send Chat Message", callback_data="chat_send")],
            [
                InlineKeyboardButton("🤖  List Agents", callback_data="agent_list"),
                InlineKeyboardButton("📋  List Tasks", callback_data="task_list"),
            ],
            [InlineKeyboardButton("⚡  Execute Command", callback_data="exec_cmd")],
            [
                InlineKeyboardButton("📥  List Downloads", callback_data="download_list"),
                InlineKeyboardButton("🔄  Sync Download", callback_data="download_sync"),
            ],
            [InlineKeyboardButton("🔑  List Creds", callback_data="creds_list")],
            [
                InlineKeyboardButton("➕  Add Creds", callback_data="creds_add"),
                InlineKeyboardButton("✏️  Edit Creds", callback_data="creds_edit"),
            ],
            [InlineKeyboardButton("🗑️  Remove Creds", callback_data="creds_remove")],
            [InlineKeyboardButton("🔐  Re-Login", callback_data="relogin")],
        ]
    )


def cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="cancel")]])


def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]])
