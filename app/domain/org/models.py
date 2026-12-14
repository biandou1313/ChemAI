"""School organization models."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.domain.identity.models import Student, Teacher


class School(Base):
    __tablename__ = "schools"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    region: Mapped[str | None] = mapped_column(String(128))
    address: Mapped[str | None] = mapped_column(String(256))
    phone: Mapped[str | None] = mapped_column(String(32))
    term: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    grades: Mapped[list[Grade]] = relationship(back_populates="school")
    teachers: Mapped[list[Teacher]] = relationship(back_populates="school")


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    school_year: Mapped[str | None] = mapped_column(String(32))

    school: Mapped[School] = relationship(back_populates="grades")
    classes: Mapped[list[Class]] = relationship(back_populates="grade")


class Class(Base):
    __tablename__ = "classes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    grade_id: Mapped[int] = mapped_column(ForeignKey("grades.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    head_teacher_id: Mapped[int | None] = mapped_column(ForeignKey("teachers.id"), nullable=True)
    student_count: Mapped[int] = mapped_column(Integer, default=0)
    stage: Mapped[str | None] = mapped_column(String(32))
    subject: Mapped[str] = mapped_column(String(32), default="化学")

    grade: Mapped[Grade] = relationship(back_populates="classes")
    students: Mapped[list[Student]] = relationship(back_populates="class_")
    teacher_links: Mapped[list[TeacherClassSubject]] = relationship(back_populates="class_")


class TeacherClassSubject(Base):
    __tablename__ = "teacher_class_subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"), nullable=False, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"), nullable=False, index=True)
    is_head_teacher: Mapped[bool] = mapped_column(default=False)

    teacher: Mapped[Teacher] = relationship(back_populates="class_links")
    class_: Mapped[Class] = relationship(back_populates="teacher_links")
