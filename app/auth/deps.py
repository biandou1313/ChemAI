"""FastAPI dependencies: current user + require_permission."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session, joinedload

from app.auth.permissions import has_permission
from app.auth.security import TokenError, parse_access_token
from app.core.db import get_db
from app.domain.identity.models import (
    ROLE_ADMIN,
    ROLE_PARENT,
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    Account,
)

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class CurrentUser:
    account_id: int
    role: str
    school_id: int | None
    teacher_id: int | None = None
    student_id: int | None = None
    parent_id: int | None = None
    teacher_sub_role: str | None = None


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> CurrentUser:
    if creds is None or not creds.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="AUTHENTICATION_REQUIRED")
    try:
        payload = parse_access_token(creds.credentials)
    except TokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="TOKEN_EXPIRED") from None

    user_id = int(payload["user_id"])
    account = (
        db.query(Account)
        .options(
            joinedload(Account.teacher),
            joinedload(Account.student),
            joinedload(Account.parent),
        )
        .filter(Account.id == user_id)
        .one_or_none()
    )
    if account is None or not account.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="AUTHENTICATION_REQUIRED")

    school_id: int | None = None
    teacher_sub: str | None = None
    if account.role == ROLE_TEACHER or account.role == ROLE_ADMIN:
        if account.teacher is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="AUTHENTICATION_REQUIRED")
        if account.teacher.status != STATUS_APPROVED and account.role != ROLE_ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
        school_id = account.teacher.school_id
        teacher_sub = account.teacher.role
        if account.role == ROLE_ADMIN:
            teacher_sub = account.teacher.role
    elif account.role == ROLE_STUDENT:
        if account.student is None or account.student.status != STATUS_APPROVED:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
    elif account.role == ROLE_PARENT:
        if account.parent is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="AUTHENTICATION_REQUIRED")
        school_id = None
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="AUTHENTICATION_REQUIRED")

    return CurrentUser(
        account_id=account.id,
        role=account.role,
        school_id=school_id,
        teacher_id=account.teacher_id,
        student_id=account.student_id,
        parent_id=account.parent_id,
        teacher_sub_role=teacher_sub,
    )


def require_permission(resource: str, action: str):
    def _dep(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        ok = has_permission(
            top_role=user.role,
            resource=resource,
            action=action,
            teacher_sub_role=user.teacher_sub_role,
        )
        if not ok:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
        return user

    return _dep
