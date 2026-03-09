from __future__ import annotations

from typing import Any

import aiohttp

from .config import Settings
from .state import BotState


class AdaptixApi:
    def __init__(self, settings: Settings, state: BotState) -> None:
        self._settings = settings
        self._state = state

    async def post(self, path: str, payload: dict[str, Any], token: str | None = None) -> dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        url = f"{self._settings.adaptix_base_url}{path}"
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers, ssl=False) as response:
                try:
                    return await response.json()
                except Exception:
                    return {
                        "ok": False,
                        "message": await response.text(),
                        "_status": response.status,
                    }

    async def get(self, path: str, token: str, params: dict[str, Any] | None = None) -> dict[str, Any] | list[dict[str, Any]]:
        headers = {"Authorization": f"Bearer {token}"}
        url = f"{self._settings.adaptix_base_url}{path}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params, ssl=False) as response:
                try:
                    return await response.json()
                except Exception:
                    return {
                        "ok": False,
                        "message": await response.text(),
                        "_status": response.status,
                    }

    async def ensure_token(self, user_id: int) -> str | None:
        if user_id not in self._state.sessions:
            data = await self.post(
                "/login",
                {
                    "username": self._settings.adaptix_user,
                    "password": self._settings.adaptix_pass,
                },
            )
            if "access_token" not in data:
                return None

            self._state.sessions[user_id] = {
                "access_token": data["access_token"],
                "refresh_token": data.get("refresh_token", ""),
            }

        return self._state.sessions[user_id]["access_token"]

    async def fetch_agents(self, user_id: int, token: str) -> list[dict[str, Any]]:
        data = await self.get("/agent/list", token)
        agents = data if isinstance(data, list) else (data.get("agents") or [])
        self._state.cache.setdefault(user_id, {})["agents"] = {agent["a_id"]: agent for agent in agents}
        return agents

    async def fetch_and_cache_creds(self, user_id: int, token: str) -> list[dict[str, Any]]:
        data = await self.get("/creds/list", token)
        creds = data if isinstance(data, list) else (data.get("creds") or [])
        self._state.cache.setdefault(user_id, {})["creds"] = {cred["c_creds_id"]: cred for cred in creds}
        return creds
