import pytest

from stealth_browser_framework.schemas import SessionActionRequest, SessionCreateRequest
from stealth_browser_framework.service import BrowserService, InMemorySessionStore, ProfileLoader
from stealth_browser_framework.settings import Settings


@pytest.mark.asyncio
async def test_profile_loader_reads_profiles() -> None:
    service = BrowserService(
        Settings(profile_config_path="/service/src/config/profiles.yml", backend_type="mock", pool_size=2),
        ProfileLoader("/service/src/config/profiles.yml"),
        InMemorySessionStore(),
    )

    profiles = await service.list_profiles()
    assert len(profiles) == 2
    assert profiles[0].id == "market-intel"


@pytest.mark.asyncio
async def test_session_actions_update_record() -> None:
    service = BrowserService(
        Settings(profile_config_path="/service/src/config/profiles.yml", backend_type="mock", pool_size=2),
        ProfileLoader("/service/src/config/profiles.yml"),
        InMemorySessionStore(),
    )

    created = await service.create_session(SessionCreateRequest(profile_id="market-intel", start_url="https://example.test"))
    updated = await service.run_action(created.session_id, SessionActionRequest(action="capture_text"))

    assert updated.actions == ["capture_text"]
    assert updated.metadata["last_action"]["action"] == "capture_text"
