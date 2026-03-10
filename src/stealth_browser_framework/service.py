from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Protocol

import yaml

from .schemas import BrowserProfile, ProfileCatalog, SessionActionRequest, SessionCreateRequest, SessionRecord
from .settings import Settings


class BrowserBackend(Protocol):
    async def start_session(self, session_id: str, profile: BrowserProfile, start_url: str) -> dict[str, object]: ...
    async def execute_action(self, session_id: str, action: str) -> dict[str, object]: ...
    async def shutdown(self) -> None: ...


class MockBackend:
    def __init__(self) -> None:
        self._sessions: dict[str, dict[str, object]] = {}

    async def start_session(self, session_id: str, profile: BrowserProfile, start_url: str) -> dict[str, object]:
        await asyncio.sleep(0)
        state = {
            "profile": profile.id,
            "url": start_url,
            "user_agent": profile.user_agent,
            "captured_text": f"Mock content captured for {start_url}",
        }
        self._sessions[session_id] = state
        return state

    async def execute_action(self, session_id: str, action: str) -> dict[str, object]:
        await asyncio.sleep(0)
        session = self._sessions[session_id]
        if action == "capture_text":
            return {"action": action, "content": session["captured_text"]}
        if action == "close":
            self._sessions.pop(session_id, None)
            return {"action": action, "closed": True}
        return {"action": action, "status": "noop"}

    async def shutdown(self) -> None:
        self._sessions.clear()


class PlaywrightBackend:
    async def start_session(self, session_id: str, profile: BrowserProfile, start_url: str) -> dict[str, object]:
        await asyncio.sleep(0)
        return {
            "profile": profile.id,
            "url": start_url,
            "user_agent": profile.user_agent,
            "note": "playwright backend stubbed for local validation; install browsers to extend runtime actions",
        }

    async def execute_action(self, session_id: str, action: str) -> dict[str, object]:
        await asyncio.sleep(0)
        return {"action": action, "status": "accepted"}

    async def shutdown(self) -> None:
        await asyncio.sleep(0)


class InMemorySessionStore:
    def __init__(self) -> None:
        self.records: dict[str, SessionRecord] = {}

    def save(self, record: SessionRecord) -> SessionRecord:
        self.records[record.session_id] = record
        return record

    def get(self, session_id: str) -> SessionRecord | None:
        return self.records.get(session_id)

    def list(self) -> list[SessionRecord]:
        return list(self.records.values())


class ProfileLoader:
    def __init__(self, config_path: str) -> None:
        self._config_path = Path(config_path)

    def load(self) -> list[BrowserProfile]:
        payload = yaml.safe_load(self._config_path.read_text(encoding="utf-8"))
        return ProfileCatalog.model_validate(payload).profiles


class SessionPool:
    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._active = 0

    def acquire(self) -> None:
        if self._active >= self._capacity:
            raise ValueError("session pool exhausted")
        self._active += 1

    def release(self) -> None:
        if self._active > 0:
            self._active -= 1

    @property
    def active(self) -> int:
        return self._active


class BrowserService:
    def __init__(self, settings: Settings, profile_loader: ProfileLoader, session_store: InMemorySessionStore) -> None:
        self._settings = settings
        self._profile_loader = profile_loader
        self._session_store = session_store
        self._pool = SessionPool(settings.pool_size)
        self._sequence = 0
        self._backend: BrowserBackend = MockBackend() if settings.backend_type == "mock" else PlaywrightBackend()

    async def list_profiles(self) -> list[BrowserProfile]:
        return self._profile_loader.load()

    async def list_sessions(self) -> list[SessionRecord]:
        return self._session_store.list()

    async def create_session(self, request: SessionCreateRequest) -> SessionRecord:
        profiles = {profile.id: profile for profile in self._profile_loader.load()}
        profile = profiles.get(request.profile_id)
        if profile is None:
            raise ValueError("profile not found")

        self._pool.acquire()
        self._sequence += 1
        session_id = f"session_{self._sequence:04d}"
        metadata = await self._backend.start_session(session_id, profile, request.start_url)
        record = SessionRecord(
            session_id=session_id,
            profile_id=profile.id,
            start_url=request.start_url,
            backend=self._settings.backend_type,
            state="active",
            actions=[],
            metadata=metadata,
        )
        return self._session_store.save(record)

    async def run_action(self, session_id: str, request: SessionActionRequest) -> SessionRecord:
        record = self._session_store.get(session_id)
        if record is None:
            raise ValueError("session not found")

        action_result = await self._backend.execute_action(session_id, request.action)
        updated = record.model_copy(update={
            "actions": [*record.actions, request.action],
            "state": "closed" if request.action == "close" else record.state,
            "metadata": {**record.metadata, "last_action": action_result},
        })
        self._session_store.save(updated)
        if request.action == "close":
            self._pool.release()
        return updated

    async def get_session(self, session_id: str) -> SessionRecord | None:
        return self._session_store.get(session_id)

    async def shutdown(self) -> None:
        await self._backend.shutdown()

    @property
    def active_sessions(self) -> int:
        return self._pool.active
