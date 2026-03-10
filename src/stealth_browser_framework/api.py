from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from .schemas import SessionActionRequest, SessionCreateRequest, SessionRecord
from .service import BrowserService, InMemorySessionStore, ProfileLoader
from .settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        service = BrowserService(settings, ProfileLoader(settings.profile_config_path), InMemorySessionStore())
        app.state.service = service
        yield
        await service.shutdown()

    app = FastAPI(title=settings.app_name, lifespan=lifespan)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"service": settings.app_name, "status": "ok"}

    @app.get("/readyz")
    async def readyz() -> dict[str, object]:
        return {"service": settings.app_name, "ready": True, "backend": settings.backend_type}

    @app.get("/profiles")
    async def profiles() -> dict[str, object]:
        loaded = await app.state.service.list_profiles()
        return {"profiles": [profile.model_dump(mode="json") for profile in loaded]}

    @app.get("/sessions")
    async def sessions() -> dict[str, object]:
        active = await app.state.service.list_sessions()
        return {"active_sessions": app.state.service.active_sessions, "sessions": [item.model_dump(mode="json") for item in active]}

    @app.post("/sessions")
    async def create_session(request: SessionCreateRequest) -> SessionRecord:
        try:
            return await app.state.service.create_session(request)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/sessions/{session_id}/actions")
    async def run_action(session_id: str, request: SessionActionRequest) -> SessionRecord:
        try:
            return await app.state.service.run_action(session_id, request)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return app
