"""Parent login, bind, child-scoped reads."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.deps import CurrentUser, get_current_user, require_permission
from app.core.db import get_db
from app.domain.identity.models import Student
from app.services.auth_service import (
    AuthError,
    assert_parent_bound,
    bind_parent_student,
    parent_login,
    register_parent,
)

public_router = APIRouter(prefix="/api/parent", tags=["parent"])
protected_router = APIRouter(
    prefix="/api/parent",
    tags=["parent"],
    dependencies=[Depends(get_current_user)],
)


class ParentLoginBody(BaseModel):
    username: str
    password: str


class ParentRegisterBody(BaseModel):
    username: str
    password: str
    name: str
    phone: str | None = None


class BindBody(BaseModel):
    student_id: int
    bind_code: str


@public_router.post("/login")
def parent_login_route(body: ParentLoginBody, db: Session = Depends(get_db)):
    try:
        return parent_login(db, username=body.username, password=body.password)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


@public_router.post("/register")
def parent_register_route(body: ParentRegisterBody, db: Session = Depends(get_db)):
    try:
        account = register_parent(
            db, username=body.username, password=body.password, name=body.name, phone=body.phone
        )
        return {"success": True, "data": {"account_id": account.id}}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


@protected_router.post("/bind")
def parent_bind(
    body: BindBody,
    user: CurrentUser = Depends(require_permission("parent", "bind")),
    db: Session = Depends(get_db),
):
    if user.parent_id is None:
        raise HTTPException(status_code=403, detail="PERMISSION_DENIED")
    try:
        binding = bind_parent_student(
            db, parent_id=user.parent_id, student_id=body.student_id, bind_code=body.bind_code
        )
        return {"success": True, "data": {"binding_id": binding.id}}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


@protected_router.get("/child/{student_id}")
def parent_child(
    student_id: int,
    user: CurrentUser = Depends(require_permission("student", "read")),
    db: Session = Depends(get_db),
):
    if user.parent_id is None:
        raise HTTPException(status_code=403, detail="PERMISSION_DENIED")
    try:
        assert_parent_bound(db, parent_id=user.parent_id, student_id=student_id)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e
    student = db.query(Student).filter(Student.id == student_id).one_or_none()
    if student is None:
        raise HTTPException(status_code=404, detail="RESOURCE_NOT_FOUND")
    return {"success": True, "data": {"id": student.id, "name": student.name, "class_id": student.class_id}}
