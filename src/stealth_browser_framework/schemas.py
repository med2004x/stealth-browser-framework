from typing import Any

from pydantic import BaseModel, Field


class Viewport(BaseModel):
    width: int = Field(gt=0)
    height: int = Field(gt=0)


class BrowserProfile(BaseModel):
    id: str
    user_agent: str
    locale: str
    timezone: str
    viewport: Viewport


class ProfileCatalog(BaseModel):
    profiles: list[BrowserProfile]


class SessionCreateRequest(BaseModel):
    profile_id: str
    start_url: str


class SessionActionRequest(BaseModel):
    action: str


class SessionRecord(BaseModel):
    session_id: str
    profile_id: str
    start_url: str
    backend: str
    state: str
    actions: list[str]
    metadata: dict[str, Any]
