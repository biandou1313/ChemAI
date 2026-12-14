"""Alembic revision chain on clean SQLite."""

from __future__ import annotations

import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text


def _alembic_cfg(db_url: str) -> Config:
    root = Path(__file__).resolve().parents[1]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    cfg.set_main_option("script_location", str(root / "alembic"))
    return cfg


def test_upgrade_head_and_downgrade(tmp_path, monkeypatch):
    db_path = tmp_path / "mig.db"
    db_url = f"sqlite:///{db_path.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    from app.core.config import get_settings

    get_settings.cache_clear()

    cfg = _alembic_cfg(db_url)
    command.upgrade(cfg, "head")

    engine = create_engine(db_url)
    tables = set(inspect(engine).get_table_names())
    assert "accounts" in tables
    assert "schools" in tables
    assert "exam_records" in tables
    assert "upload_sessions" in tables
    assert "alembic_version" in tables

    with engine.connect() as conn:
        ver = conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
    assert ver == "0002_teaching_ocr"

    command.downgrade(cfg, "-1")
    tables_after = set(inspect(engine).get_table_names())
    assert "exam_records" not in tables_after
    assert "accounts" in tables_after

    with engine.connect() as conn:
        ver2 = conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
    assert ver2 == "0001_identity_org"

    command.upgrade(cfg, "head")
    get_settings.cache_clear()
