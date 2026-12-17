"""diagnosis barrier_last_updated + override logs

Revision ID: 0004_diagnosis_engine
Revises: 0003_exam_bank_lifecycle
Create Date: 2026-12-15
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0004_diagnosis_engine"
down_revision: Union[str, Sequence[str], None] = "0003_exam_bank_lifecycle"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("students") as batch:
        batch.add_column(sa.Column("barrier_last_updated", sa.DateTime(timezone=True), nullable=True))

    op.create_table(
        "diagnosis_override_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("teacher_id", sa.Integer(), nullable=False),
        sa.Column("barrier_type", sa.String(length=32), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.ForeignKeyConstraint(["teacher_id"], ["teachers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_diagnosis_override_logs_student_id", "diagnosis_override_logs", ["student_id"])
    op.create_index("ix_diagnosis_override_logs_teacher_id", "diagnosis_override_logs", ["teacher_id"])


def downgrade() -> None:
    op.drop_index("ix_diagnosis_override_logs_teacher_id", table_name="diagnosis_override_logs")
    op.drop_index("ix_diagnosis_override_logs_student_id", table_name="diagnosis_override_logs")
    op.drop_table("diagnosis_override_logs")
    with op.batch_alter_table("students") as batch:
        batch.drop_column("barrier_last_updated")
