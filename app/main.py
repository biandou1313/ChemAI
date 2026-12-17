"""ChemAI FastAPI entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import auth as auth_api
from app.api import diagnosis as diagnosis_api
from app.api import exam as exam_api
from app.api import exam_bank as exam_bank_api
from app.api import ocr as ocr_api
from app.api import parent as parent_api
from app.api import question as question_api
from app.api import teacher_applications as teacher_app_api
from app.auth.middleware import AuthMiddleware
from app.core.config import get_settings


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Import domain registry so metadata is loaded for any tooling.
    import app.domain.registry  # noqa: F401

    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.add_middleware(AuthMiddleware)

    app.include_router(auth_api.router)
    app.include_router(parent_api.public_router)
    app.include_router(parent_api.protected_router)
    app.include_router(teacher_app_api.router)
    app.include_router(question_api.router)
    app.include_router(exam_api.router)
    app.include_router(exam_bank_api.router)
    app.include_router(ocr_api.router)
    app.include_router(diagnosis_api.router)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
