"""Teacher onboarding approval."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.deps import CurrentUser, get_current_user, require_permission
from app.core.db import get_db
from app.domain.identity.models import STATUS_PENDING, TeacherApplication
from app.services.auth_service import AuthError, approve_teacher_application

router = APIRouter(
    prefix="/api/teacher-applications",
    tags=["teacher-applications"],
    dependencies=[Depends(get_current_user)],
)


class ApplicationCreate(BaseModel):
    name: str
    phone: str
    school_name: str
    subject: str = "化学"


class ApproveBody(BaseModel):
    school_id: int


@router.post("")
def create_application(body: ApplicationCreate, db: Session = Depends(get_db)):
    app = TeacherApplication(
        name=body.name,
        phone=body.phone,
        school_name=body.school_name,
        subject=body.subject,
        status=STATUS_PENDING,
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return {"success": True, "data": {"id": app.id, "status": app.status}}


@router.post("/{application_id}/approve")
def approve(
    application_id: int,
    body: ApproveBody,
    user: CurrentUser = Depends(require_permission("teacher", "create")),
    db: Session = Depends(get_db),
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="PERMISSION_DENIED")
    try:
        account = approve_teacher_application(
            db,
            application_id=application_id,
            school_id=body.school_id,
            reviewer_account_id=user.account_id,
        )
        return {"success": True, "data": {"account_id": account.id, "username": account.username}}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e
