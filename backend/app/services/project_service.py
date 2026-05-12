from datetime import date, datetime

from app.services import (
    task_service,
    vector_service,
    llm_service,
    db_service as conn,
)

from app.schemas.project import (
    ProjectOut,
    ProjectCardOut,
    ProjectDetailOut,
    ProjectCreate,
    MemberSummary,
    AIInsight,
)

from app.schemas.person import (
    PersonOut,
    PersonCreate,
    ProjectMini,
)

from app.schemas.change_log import ChangeLogEntry

from app.utils import graph

from app.schemas.common import (
    SituationBadge,
    WorkloadLevel,
)

from fastapi import (
    HTTPException,
    UploadFile,
    status,
)

import csv
import io
import asyncio

async def get_projects():

    rows = await conn.fetch_all(
        """
        SELECT project_id, project_name
        FROM projects
        """
    )

    return [
        {
            "project_id": r["project_id"],
            "project_name": r["project_name"],
        }
        for r in rows
    ]
    
# PROJECT LIST
async def get_all(
    status=None,
    region=None,
    contract_type=None,
):

    query = """
    SELECT *
    FROM projects
    WHERE 1=1
    """

    params = []

    if status:
        query += f" AND status = ${len(params)+1}"
        params.append(status)

    if region:
        query += f" AND region = ${len(params)+1}"
        params.append(region)

    if contract_type:
        query += f" AND contract_type = ${len(params)+1}"
        params.append(contract_type)


    # PROJECTS


    rows = await conn.fetch_all(
        query,
        *params,
    )

    if not rows:
        return []

    project_ids = [
        p["project_id"]
        for p in rows
    ]


    # TASK STATS + MEMBERS (PARALLEL)
    task_rows, member_rows = await asyncio.gather(

        conn.fetch_all("""
            SELECT
                project_id,
                COUNT(*) as total,
                COUNT(*) FILTER (
                    WHERE status = 'DONE'
                ) as completed
            FROM tasks
            WHERE project_id = ANY($1)
            GROUP BY project_id
        """, project_ids),

        conn.fetch_all("""
            SELECT
                pm.project_id,
                pe.person_id,
                pe.display_name
            FROM project_members pm
            JOIN people pe
                ON pe.person_id = pm.person_id
            WHERE pm.project_id = ANY($1)
        """, project_ids)
    )


    # TASK MAP
    task_map = {
        t["project_id"]: {
            "total": t["total"],
            "completed": t["completed"],
        }
        for t in task_rows
    }


    # MEMBERS MAP
    members_map = {}

    for m in member_rows:

        pid = m["project_id"]

        if pid not in members_map:
            members_map[pid] = []

        initials = "".join(
            n[0]
            for n in m["display_name"].split()
            if n
        ).upper()

        members_map[pid].append(
            MemberSummary(
                person_id=m["person_id"],
                display_name=m["display_name"],
                initials=initials,
            )
        )


    # BUILD RESPONSE
    results = []

    for p in rows:

        project_id = p["project_id"]

        stats = task_map.get(
            project_id,
            {
                "total": 0,
                "completed": 0,
            }
        )

        total = stats["total"]
        completed = stats["completed"]

        progress = (
            int((completed / total) * 100)
            if total > 0
            else 0
        )

        score = progress

        badge = (
            SituationBadge.CRITICAL
            if score < 50
            else SituationBadge.AT_RISK
            if score < 75
            else SituationBadge.ON_TRACK
        )

        results.append(
            ProjectCardOut(
                project_id=project_id,
                project_name=p["project_name"],
                region=p["region"],
                contract_type=p["contract_type"],
                status=badge,
                progress=progress,
                tasks_completed=completed,
                tasks_total=total,
                target_end_date=p["target_end_date"],
                members=members_map.get(project_id, []),
            )
        )

    return results


# =====================================================
# PROJECT METRICS HELPERS (Optimized)
# =====================================================

async def compute_project_progress(conn, project_ids: list[str]):
    """Batch compute progress, completed, and total tasks per project."""
    rows = await conn.fetch_all(
        """
        SELECT
            project_id,
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE status = 'DONE') AS completed
        FROM tasks
        WHERE project_id = ANY($1)
        GROUP BY project_id
        """,
        project_ids,
    )
    progress_map = {}
    for r in rows:
        total = r["total"] or 0
        completed = r["completed"] or 0
        progress = int((completed / total) * 100) if total else 0
        progress_map[r["project_id"]] = {
            "progress": progress,
            "completed": completed,
            "total": total,
        }
    return progress_map


async def compute_project_status(progress: int) -> str:
    """Return project health/situation badge based on progress percentage."""
    if progress < 50:
        return SituationBadge.CRITICAL
    if progress < 75:
        return SituationBadge.AT_RISK
    return SituationBadge.ON_TRACK


async def list_project_members(conn, project_ids: list[str]):
    """Return mapping of project_id -> list of MemberSummary objects."""
    rows = await conn.fetch_all(
        """
        SELECT
            pm.project_id,
            pe.person_id,
            pe.display_name
        FROM project_members pm
        JOIN people pe ON pe.person_id = pm.person_id
        WHERE pm.project_id = ANY($1)
        """,
        project_ids,
    )
    members_map: dict[str, list[MemberSummary]] = {}
    for r in rows:
        pid = r["project_id"]
        initials = "".join([n[0] for n in r["display_name"].split() if n]).upper()
        members_map.setdefault(pid, []).append(
            MemberSummary(
                person_id=r["person_id"],
                display_name=r["display_name"],
                initials=initials,
            )
        )
    return members_map


# =====================================================
# PROJECT LIST (Optimized get_all)
# =====================================================

async def get_all(status=None, region=None, contract_type=None):
    """Return all projects with computed progress, status, health, and members."""
    params = []
    query = "SELECT * FROM projects WHERE 1=1"

    if status:
        query += f" AND status = ${len(params)+1}"
        params.append(status)
    if region:
        query += f" AND region = ${len(params)+1}"
        params.append(region)
    if contract_type:
        query += f" AND contract_type = ${len(params)+1}"
        params.append(contract_type)

    rows = await conn.fetch_all(query, *params)
    if not rows:
        return []

    project_ids = [r["project_id"] for r in rows]

    # Batch fetch compute data concurrently
    progress_map, members_map = await asyncio.gather(
        compute_project_progress(conn, project_ids),
        list_project_members(conn, project_ids),
    )

    results = []
    for p in rows:
        pid = p["project_id"]
        metrics = progress_map.get(pid, {"progress": 0, "completed": 0, "total": 0})
        progress = metrics["progress"]
        completed = metrics["completed"]
        total = metrics["total"]
        badge = await compute_project_status(progress)
        health_score = min(progress + 10, 100)

        results.append(
            ProjectCardOut(
                project_id=pid,
                project_name=p["project_name"],
                region=p["region"],
                contract_type=p["contract_type"],
                status=badge,
                progress=progress,
                health_score=health_score,
                tasks_completed=completed,
                tasks_total=total,
                target_end_date=p["target_end_date"],
                members=members_map.get(pid, []),
            )
        )

    return results
    
# PROJECT DETAIL
async def get_by_id(project_id: str):

    row = await conn.fetch_one(
        """
        SELECT *
        FROM projects
        WHERE project_id = $1
        """,
        project_id,
    )

    if not row:
        raise ValueError("Project not found")

    progress, completed, total = await compute_project_progress(
        project_id
    )

    members = await conn.fetch_all(
        """
        SELECT
            pe.person_id,
            pe.display_name
        FROM people pe
        JOIN project_members pm
            ON pe.person_id = pm.person_id
        WHERE pm.project_id = $1
        """,
        project_id,
    )

    member_summary = [
        MemberSummary(
            person_id=m["person_id"],
            display_name=m["display_name"],
            initials="".join(
                [n[0] for n in m["display_name"].split()]
            ).upper(),
        )
        for m in members
    ]

    insight = await get_project_ai_insight(project_id)

    changes = await get_change_log(project_id)

    return ProjectDetailOut(
        project_id=row["project_id"],
        project_name=row["project_name"],
        status=row["status"],
        progress=progress,
        tasks_completed=completed,
        tasks_total=total,
        target_end_date=row["target_end_date"],
        members=member_summary,
        region=row["region"],
        contract_type=row["contract_type"],
        start_date=row["start_date"],
        ai_insight=insight,
        change_log=changes,
    )


# CREATE PROJECT

# PROJECT PROGRESS
async def compute_project_progress(project_id: str):

    completed = await conn.fetch_val(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE project_id = $1
          AND status = 'Completed'
        """,
        project_id,
    ) or 0

    total = await conn.fetch_val(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE project_id = $1
        """,
        project_id,
    ) or 0

    progress = int((completed / total) * 100) if total > 0 else 0

    return progress, completed, total

# PROJECT STATUS
async def compute_project_status(project_id: str) -> SituationBadge:

    rows = await conn.fetch_all(
        """
        SELECT status, planned_due
        FROM tasks
        WHERE project_id = $1
        """,
        project_id,
    )

    if not rows:
        return SituationBadge.ON_TRACK

    total = len(rows)
    completed = sum(1 for r in rows if r["status"] == "Completed")

    overdue = sum(
        1 for r in rows
        if r["planned_due"] and r["planned_due"] < date.today()
    )

    progress = (completed / total) * 100
    overdue_ratio = overdue / total

    score = (progress * 0.7) - (overdue_ratio * 100 * 0.3)

    if score < 50:
        return SituationBadge.CRITICAL
    elif score < 75:
        return SituationBadge.AT_RISK
    else:
        return SituationBadge.ON_TRACK

# UPDATE PROJECT STATUS (SOURCE OF TRUTH)
async def update_project_status(project_id: str):

    status = await compute_project_status(project_id)

    await conn.execute(
        """
        UPDATE projects
        SET status = $1,
            updated_at = NOW()
        WHERE project_id = $2
        """,
        status.value,
        project_id,
    )

    return status


# CREATE PROJECT
async def create(data: ProjectCreate):

    row = await conn.execute_returning(
        """
        INSERT INTO projects (
            project_name,
            region,
            start_date,
            target_end_date,
            contract_type
        )
        VALUES ($1,$2,$3,$4,$5)
        RETURNING *
        """,
        data.project_name,
        data.region,
        data.start_date,
        data.target_end_date,
        data.contract_type,
    )

    project_id = row["project_id"]

    # compute + persist
    status = await update_project_status(project_id)

    return ProjectOut(
        project_id=row["project_id"],
        project_name=row["project_name"],
        region=row["region"],
        start_date=row["start_date"],
        target_end_date=row["target_end_date"],
        contract_type=row["contract_type"],
        status=status,
    )


# DATE PARSER
def parse_date(value: str):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()
       
# ADD MEMBER
async def add_member(
    project_id: str,
    person_id: str,
):

    await conn.execute(
        """
        INSERT INTO project_members (
            project_id,
            person_id
        )
        VALUES ($1,$2)
        """,
        project_id,
        person_id,
    )

    return {
        "message": "Member added successfully"
    }


# PROJECT AI INSIGHT
async def get_project_ai_insight(project_id: str):

    score = await task_service.compute_health_score(
        project_id
    )

    comms = vector_service.search_comms(
        query="project risks",
        project_id=project_id,
    )

    summary = llm_service.generate_project_insight(
        project_id,
        score,
        comms,
        [],
    )

    return AIInsight(
        summary=summary,
        generated_at=datetime.utcnow(),
    )


# CHANGE LOG
async def get_change_log(project_id: str):

    rows = await conn.fetch_all(
        """
        SELECT
            l.id,
            l.task_id,
            l.change_type,
            l.description,
            l.created_at,
            p.display_name AS changed_by,
            t.task_title
        FROM change_log l
        LEFT JOIN people p
            ON p.person_id = l.changed_by
        LEFT JOIN tasks t
            ON t.task_id = l.task_id
        WHERE t.project_id = $1
        ORDER BY l.created_at DESC
        """,
        project_id,
    )

    return [
        ChangeLogEntry(
            id=r["id"],
            task_id=r["task_id"],
            task_title=r["task_title"],
            change_type=r["change_type"],
            description=r["description"],
            created_at=r["created_at"],
            changed_by=r["changed_by"],
        )
        for r in rows
    ]