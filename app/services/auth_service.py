"""Auth / identity application services."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.auth.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    parse_refresh_token,
    verify_password,
)
from app.domain.identity.models import (
    ROLE_ADMIN,
    ROLE_PARENT,
    ROLE_STUDENT,
    ROLE_TEACHER,
    STATUS_APPROVED,
    STATUS_PENDING,
    TEACHER_SUB_TEACHER,
    Account,
    Parent,
    Student,
    StudentParentBinding,
    Teacher,
    TeacherApplication,
)
from app.domain.org.models import School


class AuthError(Exception):
    def __init__(self, detail: str, status_code: int = 400):
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


def _tokens_for_account(account: Account) -> dict:
    school_id = None
    if account.teacher is not None:
        school_id = account.teacher.school_id
    access = create_access_token(user_id=account.id, role=account.role, school_id=school_id)
    refresh = create_refresh_token(user_id=account.id)
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer", "role": account.role}


def login(db: Session, *, username: str, password: str) -> dict:
    account = db.query(Account).filter(Account.username == username).one_or_none()
    if account is None or not verify_password(password, account.password_hash):
        raise AuthError("AUTHENTICATION_REQUIRED", 401)
    if not account.is_active:
        raise AuthError("AUTHENTICATION_REQUIRED", 401)
    # ensure relationships loaded
    _ = account.teacher
    return _tokens_for_account(account)


def refresh(db: Session, *, refresh_token: str) -> dict:
    from app.auth.security import TokenError

    try:
        payload = parse_refresh_token(refresh_token)
    except TokenError as exc:
        raise AuthError("TOKEN_EXPIRED", 401) from exc
    account = db.query(Account).filter(Account.id == int(payload["user_id"])).one_or_none()
    if account is None or not account.is_active:
        raise AuthError("AUTHENTICATION_REQUIRED", 401)
    _ = account.teacher
    school_id = account.teacher.school_id if account.teacher else None
    access = create_access_token(user_id=account.id, role=account.role, school_id=school_id)
    return {"access_token": access, "token_type": "bearer"}


def register_student(
    db: Session,
    *,
    username: str,
    password: str,
    name: str,
    class_id: int,
) -> Account:
    if db.query(Account).filter(Account.username == username).first():
        raise AuthError("username taken", 400)
    student = Student(class_id=class_id, name=name, status=STATUS_APPROVED, bind_code=_gen_bind_code())
    db.add(student)
    db.flush()
    account = Account(
        username=username,
        password_hash=hash_password(password),
        role=ROLE_STUDENT,
        student_id=student.id,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def register_teacher_staff(
    db: Session,
    *,
    username: str,
    password: str,
    name: str,
    school_id: int,
    top_role: str = ROLE_TEACHER,
    teacher_sub_role: str = TEACHER_SUB_TEACHER,
) -> Account:
    if top_role not in {ROLE_TEACHER, ROLE_ADMIN}:
        raise AuthError("invalid role", 400)
    if db.query(Account).filter(Account.username == username).first():
        raise AuthError("username taken", 400)
    teacher = Teacher(
        school_id=school_id,
        name=name,
        status=STATUS_APPROVED,
        role=teacher_sub_role if top_role == ROLE_TEACHER else "admin",
    )
    db.add(teacher)
    db.flush()
    account = Account(
        username=username,
        password_hash=hash_password(password),
        role=top_role,
        teacher_id=teacher.id,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def parent_login(db: Session, *, username: str, password: str) -> dict:
    account = db.query(Account).filter(Account.username == username, Account.role == ROLE_PARENT).one_or_none()
    if account is None or not verify_password(password, account.password_hash):
        raise AuthError("AUTHENTICATION_REQUIRED", 401)
    if not account.is_active:
        raise AuthError("AUTHENTICATION_REQUIRED", 401)
    access = create_access_token(user_id=account.id, role=ROLE_PARENT, school_id=None)
    refresh = create_refresh_token(user_id=account.id)
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer", "role": ROLE_PARENT}


def register_parent(db: Session, *, username: str, password: str, name: str, phone: str | None = None) -> Account:
    if db.query(Account).filter(Account.username == username).first():
        raise AuthError("username taken", 400)
    parent = Parent(name=name, phone=phone)
    db.add(parent)
    db.flush()
    account = Account(
        username=username,
        password_hash=hash_password(password),
        role=ROLE_PARENT,
        parent_id=parent.id,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def approve_teacher_application(
    db: Session,
    *,
    application_id: int,
    school_id: int,
    reviewer_account_id: int,
) -> Account:
    app = db.query(TeacherApplication).filter(TeacherApplication.id == application_id).one_or_none()
    if app is None:
        raise AuthError("RESOURCE_NOT_FOUND", 404)
    if app.status != STATUS_PENDING:
        raise AuthError("already reviewed", 400)
    school = db.query(School).filter(School.id == school_id).one_or_none()
    if school is None:
        raise AuthError("RESOURCE_NOT_FOUND", 404)

    default_password = (app.phone[-6:] if app.phone and len(app.phone) >= 6 else "123456")
    username = f"t_{app.phone}"
    teacher = Teacher(
        school_id=school_id,
        name=app.name,
        phone=app.phone,
        status=STATUS_APPROVED,
        role=TEACHER_SUB_TEACHER,
    )
    db.add(teacher)
    db.flush()
    account = Account(
        username=username,
        password_hash=hash_password(default_password),
        role=ROLE_TEACHER,
        teacher_id=teacher.id,
    )
    db.add(account)
    app.status = STATUS_APPROVED
    app.reviewer_id = reviewer_account_id
    app.reviewed_at = datetime.now(UTC)
    db.commit()
    db.refresh(account)
    return account


def bind_parent_student(
    db: Session,
    *,
    parent_id: int,
    student_id: int,
    bind_code: str,
) -> StudentParentBinding:
    student = db.query(Student).filter(Student.id == student_id).one_or_none()
    if student is None or student.bind_code != bind_code:
        raise AuthError("PERMISSION_DENIED", 403)
    existing = (
        db.query(StudentParentBinding)
        .filter(
            StudentParentBinding.parent_id == parent_id,
            StudentParentBinding.student_id == student_id,
            StudentParentBinding.is_active.is_(True),
        )
        .first()
    )
    if existing:
        return existing
    binding = StudentParentBinding(parent_id=parent_id, student_id=student_id, is_active=True)
    db.add(binding)
    db.commit()
    db.refresh(binding)
    return binding


def assert_parent_bound(db: Session, *, parent_id: int, student_id: int) -> None:
    binding = (
        db.query(StudentParentBinding)
        .filter(
            StudentParentBinding.parent_id == parent_id,
            StudentParentBinding.student_id == student_id,
            StudentParentBinding.is_active.is_(True),
        )
        .first()
    )
    if binding is None:
        raise AuthError("PERMISSION_DENIED", 403)


def _gen_bind_code() -> str:
    import random

    return f"{random.randint(0, 999999):06d}"
