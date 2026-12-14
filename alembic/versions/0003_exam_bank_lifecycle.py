"""exam bank ownership + publish metadata

Revision ID: 0003_exam_bank_lifecycle
Revises: 0002_teaching_ocr
Create Date: 2026-12-14
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0003_exam_bank_lifecycle"
down_revision: Union[str, Sequence[str], None] = "0002_teaching_ocr"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("exam_records") as batch:
        batch.add_column(sa.Column("teacher_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("published_at", sa.DateTime(timezone=True), nullable=True))
        batch.add_column(sa.Column("question_count", sa.Integer(), server_default="0", nullable=False))
        batch.create_foreign_key("fk_exam_records_teacher_id", "teachers", ["teacher_id"], ["id"])
        batch.create_index("ix_exam_records_teacher_id", ["teacher_id"])

    with op.batch_alter_table("questions") as batch:
        batch.alter_column(
            "audit_status",
            existing_type=sa.String(length=32),
            server_default="pending",
            existing_nullable=False,
        )

    with op.batch_alter_table("question_sets") as batch:
        batch.add_column(sa.Column("teacher_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("description", sa.Text(), nullable=True))
        batch.add_column(sa.Column("is_system_preset", sa.Boolean(), server_default=sa.text("0"), nullable=False))
        batch.add_column(
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("(CURRENT_TIMESTAMP)"),
                nullable=False,
            )
        )
        batch.create_foreign_key("fk_question_sets_teacher_id", "teachers", ["teacher_id"], ["id"])
        batch.create_index("ix_question_sets_teacher_id", ["teacher_id"])

    with op.batch_alter_table("question_set_items") as batch:
        batch.add_column(
            sa.Column(
                "joined_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("(CURRENT_TIMESTAMP)"),
                nullable=False,
            )
        )


def downgrade() -> None:
    with op.batch_alter_table("question_set_items") as batch:
        batch.drop_column("joined_at")

    with op.batch_alter_table("question_sets") as batch:
        batch.drop_index("ix_question_sets_teacher_id")
        batch.drop_constraint("fk_question_sets_teacher_id", type_="foreignkey")
        batch.drop_column("created_at")
        batch.drop_column("is_system_preset")
        batch.drop_column("description")
        batch.drop_column("teacher_id")

    with op.batch_alter_table("questions") as batch:
        batch.alter_column(
            "audit_status",
            existing_type=sa.String(length=32),
            server_default="passed",
            existing_nullable=False,
        )

    with op.batch_alter_table("exam_records") as batch:
        batch.drop_index("ix_exam_records_teacher_id")
        batch.drop_constraint("fk_exam_records_teacher_id", type_="foreignkey")
        batch.drop_column("question_count")
        batch.drop_column("published_at")
        batch.drop_column("teacher_id")
