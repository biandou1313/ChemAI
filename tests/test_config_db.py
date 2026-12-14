"""Foundation: settings + DB session."""

from sqlalchemy import text

from app.core.config import Settings, get_settings
from app.core.db import Base


def test_settings_jwt_defaults():
    get_settings.cache_clear()
    s = Settings(
        jwt_secret="x",
        access_token_minutes=15,
        refresh_token_days=7,
        jwt_issuer="chemai",
        jwt_audience="chemai-api",
    )
    assert s.access_token_minutes == 15
    assert s.refresh_token_days == 7
    assert s.jwt_issuer == "chemai"
    assert s.jwt_audience == "chemai-api"
    assert s.jwt_algorithm == "HS256"


def test_db_session_opens(db_session):
    assert db_session.execute(text("SELECT 1")).scalar() == 1
    assert "accounts" in Base.metadata.tables
    assert "schools" in Base.metadata.tables
    assert "exam_records" in Base.metadata.tables
    assert "upload_sessions" in Base.metadata.tables
