"""Approval Service — complete lifecycle management for approvals."""

from datetime import datetime

from app.services import llm_service, vector_service, task_service, db_service
from app.utils import graph

from app.schemas.approval import (
    ApprovalCardOut,
    ApprovalListItem,
    ImpactSummary,
)

from app.schemas.snapshot import SnapshotFieldDiff


# =========================================================
# CREATE DRAFT
# =========================================================

async def create_draft(
    change,
    source_id,
    source_type,
    confidence,
    deductions,
):
    """Creates approval draft from ingestion pipeline."""

    # 2. Tambahkan await (asumsi fungsi pendukung ini juga sudah async)
    diffs = await _run_change_detection(change.task_id)

    # 3. Tambahkan await untuk LLM
    risk_reason = await llm_service.generate_risk_reason(
        task={
            "id": change.task_id,
            "type": change.change_type,
        },
        overdue_days=0,
        downstream_count=0,
        comms_signals=[],
    )

    risk_level = (
        "High"
        if "critical" in risk_reason.lower()
        else "Medium"
    )

    approval_id = f"APR-{datetime.utcnow().timestamp()}"

    # 4. AWAIT db_service, gunakan $1, $2, dan json.dumps()
    await db_service.execute(
        """
        INSERT INTO approvals (
            approval_id,
            project_id,
            task_id,
            reviewer_id,
            change_type,
            risk_level,
            confidence,
            ai_insight,
            proposed_changes,
            impact_analysis,
            created_at,
            source,
            review_status
        )
        VALUES (
            $1, $2, $3, NULL, $4, $5, $6, $7, $8, $9, $10, $11, 'Pending'
        )
        """,
        approval_id,                                   # $1
        getattr(change, "project_id", None),           # $2
        change.task_id,                                # $3
        change.change_type,                            # $4
        risk_level,                                    # $5
        str(confidence),                               # $6
        json.dumps({"deductions": deductions or []}),  # $7 (Wajib json.dumps)
        json.dumps({}),                                # $8 (Wajib json.dumps)
        json.dumps({}),                                # $9 (Wajib json.dumps)
        datetime.utcnow(),                             # $10
        source_type                                    # $11
    )

    link_id = f"LINK-{datetime.utcnow().timestamp()}"

    # 5. AWAIT query kedua, gunakan $1, $2
    await db_service.execute(
        """
        INSERT INTO approval_sources (
            link_id,
            approval_id,
            source_type,
            reference_id
        )
        VALUES (
            $1, $2, $3, $4
        )
        """,
        link_id,      # $1
        approval_id,  # $2
        source_type,  # $3
        source_id     # $4
    )

    return approval_id

# =========================================================
# READ
# =========================================================

def get_all(
    session=None,
    review_status=None,
    risk_level=None,
    change_type=None,
    confidence=None,
):

    q = "SELECT * FROM approvals WHERE 1=1"
    params = {}

    if review_status:
        q += " AND review_status = :review_status"
        params["review_status"] = review_status

    if risk_level:
        q += " AND risk_level = :risk_level"
        params["risk_level"] = risk_level

    if change_type:
        q += " AND change_type = :change_type"
        params["change_type"] = change_type

    q += " ORDER BY created_at DESC"

    rows = db_service.fetch_all(q, params)

    return [_build_card(r, session) for r in rows]


def get_by_id(session, approval_id: str):

    row = db_service.fetch_one(
        "SELECT * FROM approvals WHERE approval_id=:id",
        {"id": approval_id},
    )

    if not row:
        raise ValueError("Approval not found")

    return _build_card(row, session)


def count_pending(session):

    result = db_service.fetch_val(
        """
        SELECT COUNT(*)
        FROM approvals
        WHERE review_status='Pending'
        """
    )

    return int(result or 0)


def get_recent(session, limit: int = 5):

    rows = db_service.fetch_all(
        """
        SELECT *
        FROM approvals
        ORDER BY created_at DESC
        LIMIT :limit
        """,
        {"limit": limit},
    )

    return [
        ApprovalListItem(
            approval_id=r["approval_id"],
            task_title=r["change_type"],
            task_id=r["task_id"],
            project_id=r["project_id"],
            change_type=r["change_type"],
            confidence=r["confidence"],
            source_preview=r["source"],
            review_status=r["review_status"],
            created_at=r["created_at"],
        )
        for r in rows
    ]


# =========================================================
# ACTIONS
# =========================================================

def approve(session, approval_id: str, reviewer_id: str):

    approval = db_service.fetch_one(
        "SELECT * FROM approvals WHERE approval_id=:id",
        {"id": approval_id},
    )

    if not approval:
        raise ValueError("Approval not found")

    task_service.apply_approved_change(
        session,
        approval["task_id"],
    )

    db_service.execute(
        """
        UPDATE approvals
        SET review_status='Approved',
            reviewer_id=:reviewer_id
        WHERE approval_id=:approval_id
        """,
        {
            "reviewer_id": reviewer_id,
            "approval_id": approval_id,
        },
    )

    return approval_id


def reject(session, approval_id: str, reviewer_id: str, reason: str):

    approval = db_service.fetch_one(
        "SELECT * FROM approvals WHERE approval_id=:id",
        {"id": approval_id},
    )

    if not approval:
        raise ValueError("Approval not found")

    db_service.execute(
        """
        UPDATE approvals
        SET review_status='Rejected',
            reviewer_id=:reviewer_id
        WHERE approval_id=:approval_id
        """,
        {
            "reviewer_id": reviewer_id,
            "approval_id": approval_id,
        },
    )

    return approval_id


# =========================================================
# IMPACT
# =========================================================

def simulate_impact(session, approval_id: str) -> ImpactSummary:

    approval = db_service.fetch_one(
        "SELECT * FROM approvals WHERE approval_id=:id",
        {"id": approval_id},
    )

    if not approval:
        raise ValueError("Approval not found")

    downstream = graph.get_downstream_tasks(
        session,
        approval["task_id"],
    )

    critical_path = any(
        t.get("priority") == "High"
        for t in downstream
    )

    delay = len(downstream) * 2

    return ImpactSummary(
        critical_path=critical_path,
        affected_task_ids=[t.get("task_id") for t in downstream],
        affected_task_titles=[t.get("task_title") for t in downstream],
        estimated_delay_days=delay,
        resource_conflicts=list({
            t.get("owner_id")
            for t in downstream
            if t.get("owner_id")
        }),
    )


# =========================================================
# SOURCES
# =========================================================

def get_sources(session, approval_id: str):

    return db_service.fetch_all(
        """
        SELECT source_type, reference_id
        FROM approval_sources
        WHERE approval_id=:id
        """,
        {"id": approval_id},
    )


# =========================================================
# INTERNALS
# =========================================================

def _run_change_detection(task_id: str, session):

    snapshots = db_service.fetch_all(
        """
        SELECT *
        FROM snapshots
        WHERE task_id=:id
        ORDER BY snapshot DESC
        LIMIT 2
        """,
        {"id": task_id},
    )

    if len(snapshots) < 2:
        return []

    baseline = snapshots[1]
    current = snapshots[0]

    diffs = []

    for key in current.keys():

        if key.startswith("_"):
            continue

        if baseline.get(key) != current.get(key):

            diffs.append(
                SnapshotFieldDiff(
                    field_name=key,
                    baseline_value=str(baseline.get(key)),
                    current_value=str(current.get(key)),
                )
            )

    return diffs


def _build_card(row, session):

    sources = get_sources(session, row["approval_id"])
    comparison = _run_change_detection(row["task_id"], session)
    impact = simulate_impact(session, row["approval_id"])

    return ApprovalCardOut(
        approval_id=row["approval_id"],
        task_id=row["task_id"],
        task_title=row["change_type"],
        project_id=row["project_id"],
        change_type=row["change_type"],
        risk_level=row["risk_level"],
        confidence={
            "score": row["confidence"],
            "level": row["risk_level"],
            "deductions": [],
        },
        sources=sources,
        ai_insight=row["ai_insight"] or {},
        comparison=comparison,
        downstream_impact="",
        impact_summary=impact,
        review_status=row["review_status"],
        created_at=row["created_at"],
        reviewed_at=None,
        reviewed_by=row.get("reviewer_id"),
        review_note=None,
    )