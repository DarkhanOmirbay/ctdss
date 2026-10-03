"""Initial schema: users, runs, escalations, audit log and the engine's long-term memory.

Revision ID: 0001_initial
Revises:
Create Date: 2026-10-03
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

TZ = sa.DateTime(timezone=True)


def upgrade() -> None:
    # --- application tables
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("username", sa.String(64), nullable=False),
        sa.Column("password_hash", sa.String(128), nullable=False),
        sa.Column("role", sa.String(16), nullable=False),
        sa.Column("display_name", sa.String(128), nullable=False),
        sa.Column("patient_id", sa.String(16), nullable=True),
        sa.Column("created_at", TZ, nullable=False),
    )
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    op.create_table(
        "runs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("patient_id", sa.String(16), nullable=False),
        sa.Column("scenario_id", sa.String(32), nullable=False),
        sa.Column("analysis_time", sa.DateTime, nullable=False),
        sa.Column("decision", sa.String(64), nullable=False),
        sa.Column("action", sa.String(64), nullable=True),
        sa.Column("recommendation_id", sa.Integer, nullable=True),
        sa.Column("payload", sa.JSON, nullable=False),
        sa.Column("highlight", sa.JSON, nullable=False),
        sa.Column("created_at", TZ, nullable=False),
    )
    op.create_index("ix_runs_user_id", "runs", ["user_id"])
    op.create_index("ix_runs_patient_id", "runs", ["patient_id"])
    op.create_index("ix_runs_created_at", "runs", ["created_at"])

    op.create_table(
        "escalations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("run_id", sa.Integer, sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("patient_id", sa.String(16), nullable=False),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("summary", sa.JSON, nullable=False),
        sa.Column("pdf", sa.LargeBinary, nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("created_at", TZ, nullable=False),
        sa.Column("reviewed_at", TZ, nullable=True),
        sa.Column("reviewed_by", sa.Integer, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
    )
    op.create_index("ix_escalations_patient_id", "escalations", ["patient_id"])
    op.create_index("ix_escalations_status", "escalations", ["status"])

    op.create_table(
        "audit_log",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("action", sa.String(48), nullable=False),
        sa.Column("target", sa.String(128), nullable=True),
        sa.Column("detail", sa.JSON, nullable=True),
        sa.Column("ip", sa.String(64), nullable=True),
        sa.Column("created_at", TZ, nullable=False),
    )
    op.create_index("ix_audit_log_action", "audit_log", ["action"])
    op.create_index("ix_audit_log_created_at", "audit_log", ["created_at"])

    # --- cognitive engine: long-term memory (ward.memory)
    op.create_table(
        "profile",
        sa.Column("user_id", sa.String(64), primary_key=True),
        sa.Column("data", sa.Text, nullable=False),
        sa.Column("consent_media", sa.Boolean, nullable=False),
        sa.Column("updated_at", TZ),
    )
    op.create_table(
        "meal_events",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("meal_time", sa.DateTime, nullable=False),
        sa.Column("meal_type", sa.String(16)),
        sa.Column("carbs", sa.Float), sa.Column("protein", sa.Float), sa.Column("fiber", sa.Float),
        sa.Column("foods", sa.Text),
        sa.Column("rise", sa.Float), sa.Column("peak", sa.Float),
        sa.Column("activity", sa.String(16)),
        sa.Column("importance", sa.Float),
        sa.Column("photo_path", sa.Text),
        sa.Column("source", sa.String(32)),
        sa.UniqueConstraint("user_id", "meal_time", name="uq_meal_events_user_time"),
    )
    op.create_index("ix_meal_events_user_id", "meal_events", ["user_id"])
    op.create_table(
        "recommendations",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), nullable=False),
        sa.Column("created_at", TZ),
        sa.Column("scenario", sa.String(32)),
        sa.Column("decision", sa.String(64)),
        sa.Column("action", sa.String(64)),
        sa.Column("message", sa.Text),
        sa.Column("rules", sa.Text),
        sa.Column("status", sa.String(16), nullable=False),
    )
    op.create_index("ix_recommendations_user_id", "recommendations", ["user_id"])
    op.create_table(
        "feedback",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("recommendation_id", sa.Integer, sa.ForeignKey("recommendations.id", ondelete="CASCADE")),
        sa.Column("user_id", sa.String(64)),
        sa.Column("created_at", TZ),
        sa.Column("response", sa.String(16)),
        sa.Column("note", sa.Text),
        sa.Column("barriers", sa.Text),
    )
    op.create_index("ix_feedback_user_id", "feedback", ["user_id"])
    op.create_table(
        "preferences",
        sa.Column("user_id", sa.String(64), primary_key=True),
        sa.Column("key", sa.String(64), primary_key=True),
        sa.Column("value", sa.Text),
        sa.Column("source", sa.String(32)),
        sa.Column("updated_at", TZ),
    )


def downgrade() -> None:
    for table in ("preferences", "feedback", "recommendations", "meal_events", "profile",
                  "audit_log", "escalations", "runs", "users"):
        op.drop_table(table)
