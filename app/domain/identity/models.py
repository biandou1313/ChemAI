"""Identity models — Account holds credentials only."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.domain.org.models import Class, School, TeacherClassSubject

ROLE_ADMIN = "admin"
ROLE_TEACHER = "teacher"
ROLE_STUDENT = "student"
ROLE_PARENT = "parent"

TEACHER_SUB_ADMIN = "admin"
TEACHER_SUB_ACADEMIC = "教务管理员"
TEACHER_SUB_SUBJECT_LEAD = "学科组长"
TEACHER_SUB_TEACHER = "teacher"

STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(16), default=STATUS_PENDING)
    role: Mapped[str] = mapped_column(String(32), default=TEACHER_SUB_TEACHER)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    school: Mapped[School] = relationship(back_populates="teachers")
    class_links: Mapped[list[TeacherClassSubject]] = relationship(back_populates="teacher")
    account: Mapped[Account | None] = relationship(back_populates="teacher", uselist=False)


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(16), default=STATUS_APPROVED)
    bind_code: Mapped[str | None] = mapped_column(String(6))
    barrier_profile_json: Mapped[str | None] = mapped_column(String(512))
    barrier_last_updated: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    practice_count: Mapped[int] = mapped_column(Integer, default=0)
    last_practice_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    class_: Mapped[Class] = relationship(back_populates="students")
    account: Mapped[Account | None] = relationship(back_populates="student", uselist=False)
    bindings: Mapped[list[StudentParentBinding]] = relationship(back_populates="student")


class Parent(Base):
    __tablename__ = "parents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32), unique=True)
    email: Mapped[str | None] = mapped_column(String(128))

    account: Mapped[Account | None] = relationship(back_populates="parent", uselist=False)
    bindings: Mapped[list[StudentParentBinding]] = relationship(back_populates="parent")


class Account(Base):
    __tablename__ = "accounts"
    __table_args__ = (UniqueConstraint("username", name="uq_accounts_username"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(16), nullable=False)
    teacher_id: Mapped[int | None] = mapped_column(ForeignKey("teachers.id"), unique=True)
    student_id: Mapped[int | None] = mapped_column(ForeignKey("students.id"), unique=True)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("parents.id"), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    teacher: Mapped[Teacher | None] = relationship(back_populates="account")
    student: Mapped[Student | None] = relationship(back_populates="account")
    parent: Mapped[Parent | None] = relationship(back_populates="account")


class StudentParentBinding(Base):
    __tablename__ = "student_parent_bindings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), nullable=False, index=True)
    parent_id: Mapped[int] = mapped_column(ForeignKey("parents.id"), nullable=False, index=True)
    relation: Mapped[str | None] = mapped_column(String(32))
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    student: Mapped[Student] = relationship(back_populates="bindings")
    parent: Mapped[Parent] = relationship(back_populates="bindings")


class TeacherApplication(Base):
    __tablename__ = "teacher_applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    phone: Mapped[str] = mapped_column(String(32), nullable=False)
    school_name: Mapped[str] = mapped_column(String(128), nullable=False)
    subject: Mapped[str] = mapped_column(String(32), default="化学")
    status: Mapped[str] = mapped_column(String(16), default=STATUS_PENDING)
    reviewer_id: Mapped[int | None] = mapped_column(Integer)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
