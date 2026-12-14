"""teaching and ocr tables

Revision ID: 0002_teaching_ocr
Revises: 0001_identity_org
Create Date: 2026-12-14
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002_teaching_ocr"
down_revision: Union[str, Sequence[str], None] = "0001_identity_org"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "barrier_configs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("teacher_id", sa.Integer(), nullable=False),
        sa.Column("concept_threshold", sa.Integer(), nullable=False),
        sa.Column("reading_threshold", sa.Integer(), nullable=False),
        sa.Column("expression_threshold", sa.Integer(), nullable=False),
        sa.Column("mastery_threshold", sa.Integer(), nullable=False),
        sa.Column("auto_sync", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["teacher_id"], ["teachers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_barrier_configs_teacher_id", "barrier_configs", ["teacher_id"])
    op.create_table(
        "knowledge_points",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=128), nullable=True),
        sa.Column("pubchem_cid", sa.String(length=32), nullable=True),
        sa.Column("question_count", sa.Integer(), nullable=False),
        sa.Column("error_rate", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "exam_records",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("class_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=128), nullable=False),
        sa.Column("exam_type", sa.String(length=32), nullable=False),
        sa.Column("exam_date", sa.Date(), nullable=True),
        sa.Column("participant_count", sa.Integer(), nullable=False),
        sa.Column("avg_score", sa.Float(), nullable=True),
        sa.Column("wrong_stats_json", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_exam_records_class_id", "exam_records", ["class_id"])
    op.create_table(
        "questions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("exam_id", sa.Integer(), nullable=True),
        sa.Column("stem", sa.Text(), nullable=False),
        sa.Column("options_json", sa.Text(), nullable=True),
        sa.Column("answer", sa.Text(), nullable=True),
        sa.Column("analysis", sa.Text(), nullable=True),
        sa.Column("knowledge_point_id", sa.Integer(), nullable=True),
        sa.Column("difficulty", sa.String(length=32), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("audit_status", sa.String(length=32), nullable=False),
        sa.Column("audit_report_json", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["exam_id"], ["exam_records.id"]),
        sa.ForeignKeyConstraint(["knowledge_point_id"], ["knowledge_points.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_questions_exam_id", "questions", ["exam_id"])
    op.create_table(
        "student_answers",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("exam_id", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("is_correct", sa.Boolean(), nullable=True),
        sa.Column("barrier_type", sa.String(length=32), nullable=True),
        sa.Column("consecutive_wrong", sa.Integer(), nullable=False),
        sa.Column("consecutive_correct", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["exam_id"], ["exam_records.id"]),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_student_answers_exam_id", "student_answers", ["exam_id"])
    op.create_index("ix_student_answers_question_id", "student_answers", ["question_id"])
    op.create_index("ix_student_answers_student_id", "student_answers", ["student_id"])
    op.create_table(
        "review_tasks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("history_json", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_review_tasks_question_id", "review_tasks", ["question_id"])
    op.create_index("ix_review_tasks_student_id", "review_tasks", ["student_id"])
    op.create_table(
        "warning_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("warning_type", sa.String(length=64), nullable=False),
        sa.Column("level", sa.String(length=32), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("notified_teacher", sa.Boolean(), nullable=False),
        sa.Column("notified_parent", sa.Boolean(), nullable=False),
        sa.Column("notified_student", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_warning_logs_student_id", "warning_logs", ["student_id"])
    op.create_table(
        "question_sets",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("region", sa.String(length=64), nullable=True),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("source_note", sa.String(length=256), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "question_set_items",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("question_set_id", sa.Integer(), nullable=False),
        sa.Column("question_id", sa.Integer(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["question_id"], ["questions.id"]),
        sa.ForeignKeyConstraint(["question_set_id"], ["question_sets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_question_set_items_question_id", "question_set_items", ["question_id"])
    op.create_index("ix_question_set_items_question_set_id", "question_set_items", ["question_set_id"])
    op.create_table(
        "upload_sessions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("teacher_id", sa.Integer(), nullable=False),
        sa.Column("exam_id", sa.Integer(), nullable=True),
        sa.Column("class_id", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["exam_id"], ["exam_records.id"]),
        sa.ForeignKeyConstraint(["teacher_id"], ["teachers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_upload_sessions_class_id", "upload_sessions", ["class_id"])
    op.create_index("ix_upload_sessions_exam_id", "upload_sessions", ["exam_id"])
    op.create_index("ix_upload_sessions_teacher_id", "upload_sessions", ["teacher_id"])
    op.create_table(
        "student_submissions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("exam_id", sa.Integer(), nullable=False),
        sa.Column("class_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("raw_image_path", sa.String(length=512), nullable=True),
        sa.Column("graded_image_path", sa.String(length=512), nullable=True),
        sa.Column("answers_json", sa.Text(), nullable=True),
        sa.Column("total_score", sa.Float(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("graded_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["exam_id"], ["exam_records.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_student_submissions_class_id", "student_submissions", ["class_id"])
    op.create_index("ix_student_submissions_exam_id", "student_submissions", ["exam_id"])
    op.create_index("ix_student_submissions_student_id", "student_submissions", ["student_id"])
    op.create_table(
        "grading_tasks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("upload_session_id", sa.Integer(), nullable=True),
        sa.Column("exam_id", sa.Integer(), nullable=False),
        sa.Column("class_id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("ocr_raw_json", sa.Text(), nullable=True),
        sa.Column("grade_result_json", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["exam_id"], ["exam_records.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.ForeignKeyConstraint(["upload_session_id"], ["upload_sessions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_grading_tasks_class_id", "grading_tasks", ["class_id"])
    op.create_index("ix_grading_tasks_exam_id", "grading_tasks", ["exam_id"])
    op.create_index("ix_grading_tasks_student_id", "grading_tasks", ["student_id"])
    op.create_index("ix_grading_tasks_upload_session_id", "grading_tasks", ["upload_session_id"])


def downgrade() -> None:
    op.drop_table("grading_tasks")
    op.drop_table("student_submissions")
    op.drop_table("upload_sessions")
    op.drop_table("question_set_items")
    op.drop_table("question_sets")
    op.drop_table("warning_logs")
    op.drop_table("review_tasks")
    op.drop_table("student_answers")
    op.drop_table("questions")
    op.drop_table("exam_records")
    op.drop_table("knowledge_points")
    op.drop_table("barrier_configs")
