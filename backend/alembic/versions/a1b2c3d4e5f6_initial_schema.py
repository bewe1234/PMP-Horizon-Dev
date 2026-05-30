"""Initial schema — semua tabel PMP Horizon

Revision ID: a1b2c3d4e5f6
Revises:
Create Date: 2026-05-28 12:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "a1b2c3d4e5f6"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── PostgreSQL Enum Types ───────────────────────────────────────────────────
    op.execute(
        "CREATE TYPE userrole AS ENUM ("
        "'super_admin', 'admin', 'manager', 'employee', 'viewer')"
    )
    op.execute(
        "CREATE TYPE workcardstatus AS ENUM ("
        "'draft', 'assigned', 'in_progress', 'review', 'done', 'overdue', 'cancelled')"
    )
    op.execute(
        "CREATE TYPE workcardpriority AS ENUM ('critical', 'high', 'medium', 'low')"
    )
    op.execute(
        "CREATE TYPE kpitype AS ENUM ('quantitative', 'qualitative')"
    )
    op.execute(
        "CREATE TYPE kpicategory AS ENUM ("
        "'financial', 'customer', 'internal_process', 'learning_growth')"
    )
    op.execute(
        "CREATE TYPE kpiperiod AS ENUM ('monthly', 'quarterly', 'semester', 'annual')"
    )
    op.execute(
        "CREATE TYPE kpiscorestatus AS ENUM ('exceed', 'achieve', 'below', 'critical')"
    )
    op.execute(
        "CREATE TYPE approvalstatus AS ENUM ('pending', 'approved', 'rejected', 'revision')"
    )
    op.execute(
        "CREATE TYPE slastatus AS ENUM ('on_track', 'at_risk', 'breached')"
    )
    op.execute(
        "CREATE TYPE productlifecyclestage AS ENUM ("
        "'concept', 'development', 'prototype', 'testing', "
        "'production', 'maintenance', 'end_of_life')"
    )
    op.execute(
        "CREATE TYPE dependencytype AS ENUM ("
        "'finish_to_start', 'start_to_start', 'finish_to_finish', 'start_to_finish')"
    )
    op.execute(
        "CREATE TYPE arbitrationstatus AS ENUM ('open', 'in_review', 'resolved', 'escalated')"
    )

    # ── 1. divisions ───────────────────────────────────────────────────────────
    op.create_table(
        "divisions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["parent_id"], ["divisions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_divisions_id", "divisions", ["id"])

    # ── 2. positions ───────────────────────────────────────────────────────────
    op.create_table(
        "positions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("code", sa.String(length=30), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("division_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(["division_id"], ["divisions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_positions_id", "positions", ["id"])

    # ── 3. users ───────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("employee_id", sa.String(length=20), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column(
            "role",
            postgresql.ENUM(
                "super_admin", "admin", "manager", "employee", "viewer",
                name="userrole", create_type=False,
            ),
            nullable=False,
            server_default="employee",
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("avatar_url", sa.String(length=500), nullable=True),
        sa.Column("division_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("position_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("manager_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["division_id"], ["divisions.id"]),
        sa.ForeignKeyConstraint(["manager_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["position_id"], ["positions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_employee_id", "users", ["employee_id"], unique=True)

    # ── 4. kpi_indicators ─────────────────────────────────────────────────────
    op.create_table(
        "kpi_indicators",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("code", sa.String(length=30), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "category",
            postgresql.ENUM(
                "financial", "customer", "internal_process", "learning_growth",
                name="kpicategory", create_type=False,
            ),
            nullable=False,
        ),
        sa.Column(
            "kpi_type",
            postgresql.ENUM("quantitative", "qualitative", name="kpitype", create_type=False),
            nullable=False,
            server_default="quantitative",
        ),
        sa.Column("unit", sa.String(length=50), nullable=True),
        sa.Column(
            "weight",
            sa.Numeric(precision=5, scale=2),
            nullable=False,
            server_default=sa.text("1.0"),
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("owner_division_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["owner_division_id"], ["divisions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_kpi_indicators_id", "kpi_indicators", ["id"])
    op.create_index("ix_kpi_indicators_code", "kpi_indicators", ["code"], unique=True)

    # ── 5. kpi_targets ────────────────────────────────────────────────────────
    op.create_table(
        "kpi_targets",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("indicator_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("division_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "period",
            postgresql.ENUM(
                "monthly", "quarterly", "semester", "annual",
                name="kpiperiod", create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("period_year", sa.Integer(), nullable=False),
        sa.Column("period_number", sa.Integer(), nullable=False),
        sa.Column("target_value", sa.Numeric(precision=15, scale=4), nullable=False),
        sa.Column("minimum_value", sa.Numeric(precision=15, scale=4), nullable=True),
        sa.Column("stretch_value", sa.Numeric(precision=15, scale=4), nullable=True),
        sa.ForeignKeyConstraint(["division_id"], ["divisions.id"]),
        sa.ForeignKeyConstraint(["indicator_id"], ["kpi_indicators.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_kpi_targets_id", "kpi_targets", ["id"])

    # ── 6. kpi_scores ─────────────────────────────────────────────────────────
    op.create_table(
        "kpi_scores",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("indicator_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actual_value", sa.Numeric(precision=15, scale=4), nullable=False),
        sa.Column("achievement_pct", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("weighted_score", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(
                "exceed", "achieve", "below", "critical",
                name="kpiscorestatus", create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("evidence_url", sa.String(length=500), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("scored_date", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(["indicator_id"], ["kpi_indicators.id"]),
        sa.ForeignKeyConstraint(["target_id"], ["kpi_targets.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_kpi_scores_id", "kpi_scores", ["id"])
    op.create_index("ix_kpi_scores_indicator_id", "kpi_scores", ["indicator_id"])
    op.create_index("ix_kpi_scores_user_id", "kpi_scores", ["user_id"])

    # ── 7. work_cards ─────────────────────────────────────────────────────────
    op.create_table(
        "work_cards",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("card_number", sa.String(length=30), nullable=False),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "priority",
            postgresql.ENUM(
                "critical", "high", "medium", "low",
                name="workcardpriority", create_type=False,
            ),
            nullable=False,
            server_default="medium",
        ),
        sa.Column(
            "status",
            postgresql.ENUM(
                "draft", "assigned", "in_progress", "review", "done", "overdue", "cancelled",
                name="workcardstatus", create_type=False,
            ),
            nullable=False,
            server_default="draft",
        ),
        sa.Column("planned_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("planned_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actual_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actual_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "sla_status",
            postgresql.ENUM("on_track", "at_risk", "breached", name="slastatus", create_type=False),
            nullable=False,
            server_default="on_track",
        ),
        sa.Column("sla_escalation_level", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("progress_pct", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("kpi_indicator_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("kpi_score_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("kpi_contribution_weight", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("assignee_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_by_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "approval_status",
            postgresql.ENUM(
                "pending", "approved", "rejected", "revision",
                name="approvalstatus", create_type=False,
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("output_description", sa.Text(), nullable=True),
        sa.Column("output_url", sa.String(length=500), nullable=True),
        sa.ForeignKeyConstraint(["assignee_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["created_by_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["kpi_indicator_id"], ["kpi_indicators.id"]),
        sa.ForeignKeyConstraint(["kpi_score_id"], ["kpi_scores.id"]),
        sa.ForeignKeyConstraint(["parent_id"], ["work_cards.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_work_cards_id", "work_cards", ["id"])
    op.create_index("ix_work_cards_card_number", "work_cards", ["card_number"], unique=True)
    op.create_index("ix_work_cards_status", "work_cards", ["status"])
    op.create_index("ix_work_cards_kpi_indicator_id", "work_cards", ["kpi_indicator_id"])
    op.create_index("ix_work_cards_assignee_id", "work_cards", ["assignee_id"])

    # ── 8. work_card_comments ─────────────────────────────────────────────────
    op.create_table(
        "work_card_comments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("work_card_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("author_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("parent_comment_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["author_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["parent_comment_id"], ["work_card_comments.id"]),
        sa.ForeignKeyConstraint(["work_card_id"], ["work_cards.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_work_card_comments_id", "work_card_comments", ["id"])
    op.create_index("ix_work_card_comments_work_card_id", "work_card_comments", ["work_card_id"])

    # ── 9. work_card_dependencies ─────────────────────────────────────────────
    op.create_table(
        "work_card_dependencies",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("predecessor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("successor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "dependency_type",
            postgresql.ENUM(
                "finish_to_start", "start_to_start", "finish_to_finish", "start_to_finish",
                name="dependencytype", create_type=False,
            ),
            nullable=False,
            server_default="finish_to_start",
        ),
        sa.Column("lag_days", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.ForeignKeyConstraint(["predecessor_id"], ["work_cards.id"]),
        sa.ForeignKeyConstraint(["successor_id"], ["work_cards.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("predecessor_id", "successor_id", name="uq_dep_pair"),
    )
    op.create_index("ix_work_card_dependencies_id", "work_card_dependencies", ["id"])
    op.create_index(
        "ix_work_card_dependencies_predecessor_id", "work_card_dependencies", ["predecessor_id"]
    )
    op.create_index(
        "ix_work_card_dependencies_successor_id", "work_card_dependencies", ["successor_id"]
    )

    # ── 10. approval_flows ────────────────────────────────────────────────────
    op.create_table(
        "approval_flows",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("work_card_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("current_step", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("total_steps", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column(
            "status",
            postgresql.ENUM(
                "pending", "approved", "rejected", "revision",
                name="approvalstatus", create_type=False,
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("initiated_by_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("chain_hash", sa.String(length=64), nullable=True),
        sa.ForeignKeyConstraint(["initiated_by_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["work_card_id"], ["work_cards.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_approval_flows_id", "approval_flows", ["id"])
    op.create_index("ix_approval_flows_work_card_id", "approval_flows", ["work_card_id"])

    # ── 11. approval_steps ────────────────────────────────────────────────────
    op.create_table(
        "approval_steps",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("flow_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("step_order", sa.Integer(), nullable=False),
        sa.Column("approver_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(
                "pending", "approved", "rejected", "revision",
                name="approvalstatus", create_type=False,
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("action_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("step_hash", sa.String(length=64), nullable=True),
        sa.Column("prev_step_hash", sa.String(length=64), nullable=True),
        sa.ForeignKeyConstraint(["approver_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["flow_id"], ["approval_flows.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_approval_steps_id", "approval_steps", ["id"])
    op.create_index("ix_approval_steps_flow_id", "approval_steps", ["flow_id"])

    # ── 12. rkap ──────────────────────────────────────────────────────────────
    op.create_table(
        "rkap",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "status",
            postgresql.ENUM(
                "pending", "approved", "rejected", "revision",
                name="approvalstatus", create_type=False,
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "total_budget",
            sa.Numeric(precision=20, scale=2),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column("approved_at", sa.Date(), nullable=True),
        sa.Column("approved_by_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["approved_by_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("year"),
    )
    op.create_index("ix_rkap_id", "rkap", ["id"])

    # ── 13. rkap_items ────────────────────────────────────────────────────────
    op.create_table(
        "rkap_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("rkap_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("division_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("activity_name", sa.String(length=300), nullable=False),
        sa.Column("budget_planned", sa.Numeric(precision=20, scale=2), nullable=False),
        sa.Column(
            "budget_realized",
            sa.Numeric(precision=20, scale=2),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column("q1_target", sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column("q2_target", sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column("q3_target", sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column("q4_target", sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["division_id"], ["divisions.id"]),
        sa.ForeignKeyConstraint(["rkap_id"], ["rkap.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_rkap_items_id", "rkap_items", ["id"])
    op.create_index("ix_rkap_items_rkap_id", "rkap_items", ["rkap_id"])

    # ── 14. product_lifecycles ────────────────────────────────────────────────
    op.create_table(
        "product_lifecycles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("product_code", sa.String(length=50), nullable=False),
        sa.Column("product_name", sa.String(length=200), nullable=False),
        sa.Column(
            "current_stage",
            postgresql.ENUM(
                "concept", "development", "prototype", "testing",
                "production", "maintenance", "end_of_life",
                name="productlifecyclestage", create_type=False,
            ),
            nullable=False,
            server_default="concept",
        ),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("pic_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["pic_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_product_lifecycles_id", "product_lifecycles", ["id"])
    op.create_index(
        "ix_product_lifecycles_product_code", "product_lifecycles", ["product_code"], unique=True
    )

    # ── 15. lifecycle_gates ───────────────────────────────────────────────────
    op.create_table(
        "lifecycle_gates",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("lifecycle_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("gate_order", sa.Integer(), nullable=False),
        sa.Column(
            "stage",
            postgresql.ENUM(
                "concept", "development", "prototype", "testing",
                "production", "maintenance", "end_of_life",
                name="productlifecyclestage", create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("gate_name", sa.String(length=150), nullable=False),
        sa.Column("criteria", sa.Text(), nullable=True),
        sa.Column(
            "status",
            postgresql.ENUM(
                "pending", "approved", "rejected", "revision",
                name="approvalstatus", create_type=False,
            ),
            nullable=False,
            server_default="pending",
        ),
        sa.Column("planned_date", sa.Date(), nullable=True),
        sa.Column("actual_date", sa.Date(), nullable=True),
        sa.Column("reviewer_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["lifecycle_id"], ["product_lifecycles.id"]),
        sa.ForeignKeyConstraint(["reviewer_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_lifecycle_gates_id", "lifecycle_gates", ["id"])
    op.create_index("ix_lifecycle_gates_lifecycle_id", "lifecycle_gates", ["lifecycle_id"])

    # ── 16. arbitrations ──────────────────────────────────────────────────────
    op.create_table(
        "arbitrations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "status",
            postgresql.ENUM(
                "open", "in_review", "resolved", "escalated",
                name="arbitrationstatus", create_type=False,
            ),
            nullable=False,
            server_default="open",
        ),
        sa.Column("raised_by_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("arbiter_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("resolution", sa.Text(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["arbiter_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["raised_by_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_arbitrations_id", "arbitrations", ["id"])

    # ── 17. arbitration_work_cards ────────────────────────────────────────────
    op.create_table(
        "arbitration_work_cards",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("arbitration_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("work_card_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_in_conflict", sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(["arbitration_id"], ["arbitrations.id"]),
        sa.ForeignKeyConstraint(["work_card_id"], ["work_cards.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_arbitration_work_cards_id", "arbitration_work_cards", ["id"])


def downgrade() -> None:
    # Drop tables in reverse FK-dependency order
    op.drop_table("arbitration_work_cards")
    op.drop_table("arbitrations")
    op.drop_table("lifecycle_gates")
    op.drop_table("product_lifecycles")
    op.drop_table("rkap_items")
    op.drop_table("rkap")
    op.drop_table("approval_steps")
    op.drop_table("approval_flows")
    op.drop_table("work_card_dependencies")
    op.drop_table("work_card_comments")
    op.drop_table("work_cards")
    op.drop_table("kpi_scores")
    op.drop_table("kpi_targets")
    op.drop_table("kpi_indicators")
    op.drop_table("users")
    op.drop_table("positions")
    op.drop_table("divisions")

    # Drop enum types in reverse order
    op.execute("DROP TYPE IF EXISTS arbitrationstatus")
    op.execute("DROP TYPE IF EXISTS dependencytype")
    op.execute("DROP TYPE IF EXISTS productlifecyclestage")
    op.execute("DROP TYPE IF EXISTS slastatus")
    op.execute("DROP TYPE IF EXISTS approvalstatus")
    op.execute("DROP TYPE IF EXISTS kpiscorestatus")
    op.execute("DROP TYPE IF EXISTS kpiperiod")
    op.execute("DROP TYPE IF EXISTS kpicategory")
    op.execute("DROP TYPE IF EXISTS kpitype")
    op.execute("DROP TYPE IF EXISTS workcardpriority")
    op.execute("DROP TYPE IF EXISTS workcardstatus")
    op.execute("DROP TYPE IF EXISTS userrole")
