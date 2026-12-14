"""Question routes — audit API (generate/import deferred)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.auth.deps import get_current_user, require_permission
from app.services.equation_audit_service import audit_equation_report

router = APIRouter(
    prefix="/api/question",
    tags=["question"],
    dependencies=[Depends(get_current_user)],
)


class AuditBody(BaseModel):
    equation: str = Field(..., min_length=1)
    question_id: str | None = None


@router.post("/audit")
def audit_equation_route(
    body: AuditBody,
    _user=Depends(require_permission("question", "create")),
):
    return audit_equation_report(body.equation, question_id=body.question_id)
