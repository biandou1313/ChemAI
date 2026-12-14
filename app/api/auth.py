"""Auth routes — login / register / refresh."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.services.auth_service import AuthError, login, refresh, register_student, register_teacher_staff

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginBody(BaseModel):
    username: str
    password: str


class RegisterTeacherBody(BaseModel):
    username: str
    password: str
    name: str
    school_id: int
    top_role: str = "teacher"
    teacher_sub_role: str = "teacher"


class RegisterStudentBody(BaseModel):
    username: str
    password: str
    name: str
    class_id: int


class RefreshBody(BaseModel):
    refresh_token: str = Field(..., min_length=10)


@router.post("/login")
def auth_login(body: LoginBody, db: Session = Depends(get_db)):
    try:
        return login(db, username=body.username, password=body.password)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc


@router.post("/register")
def auth_register_teacher(body: RegisterTeacherBody, db: Session = Depends(get_db)):
    """Dev/bootstrap registration for staff accounts."""
    try:
        account = register_teacher_staff(
            db,
            username=body.username,
            password=body.password,
            name=body.name,
            school_id=body.school_id,
            top_role=body.top_role,
            teacher_sub_role=body.teacher_sub_role,
        )
        return {"success": True, "data": {"account_id": account.id, "role": account.role}}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


@router.post("/register/student")
def auth_register_student(body: RegisterStudentBody, db: Session = Depends(get_db)):
    try:
        account = register_student(
            db,
            username=body.username,
            password=body.password,
            name=body.name,
            class_id=body.class_id,
        )
        return {"success": True, "data": {"account_id": account.id, "role": account.role}}
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e


@router.post("/refresh")
def auth_refresh(body: RefreshBody, db: Session = Depends(get_db)):
    try:
        return refresh(db, refresh_token=body.refresh_token)
    except AuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail) from e
