"""
Task Service — authoritative layer managing task records and related metrics.
Handles CRUD operations, risk and situation analysis, post-approval plan updates,
and project-level workload and health scoring metrics.
"""

import json
from datetime import date, datetime

from app.services import vector_service, llm_service, approval_service, db_service, project_service
from app.utils import graph
from app.schemas.task import TaskOut, TaskDetailOut, TaskCreate, TaskUpdate, TaskCreateOut
from app.schemas.dashboard import MetricCards
from app.schemas.common import SituationBadge, WorkloadLevel, TaskPriority, TaskStatus
from app.schemas.person import ProjectMini
from fastapi import UploadFile, File
from io import StringIO
import csv

# ----------------------------
# CRUD
# ----------------------------

async def get_all(
    project_id=None,
    owner_id=None,
    discipline=None,
    status=None,
    priority=None,
    situation=None,
):

    q = """
    SELECT 
        t.*,
        p.display_name AS owner_name,
        CASE
            WHEN t.planned_due < CURRENT_DATE AND t.status != 'Completed'
                THEN 'Critical'
            WHEN t.status IN ('Blocked', 'On Hold')
                THEN 'At Risk'
            ELSE 'On Track'
        END AS situation
    FROM tasks t
    LEFT JOIN people p ON p.person_id = t.owner_id
    WHERE 1=1
    """

    params = []

    if project_id:
        params.append(project_id)
        q += f" AND t.project_id = ${len(params)}"

    if owner_id:
        params.append(owner_id)
        q += f" AND t.owner_id = ${len(params)}"

    if discipline:
        params.append(discipline)
        q += f" AND t.discipline = ${len(params)}"

    if status:
        params.append(status)
        q += f" AND t.status = ${len(params)}"

    if priority:
        params.append(priority)
        q += f" AND t.priority = ${len(params)}"

    if situation:
        params.append(situation)
        q += f" AND situation = ${len(params)}"

    rows = await db_service.fetch_all(q, *params)

    result = []

    for r in rows:
        data = dict(r)

        # OPTIONAL SAFETY (boleh, tapi jangan diubah format)
        # data["situation"] sudah benar dari SQL

        result.append(TaskOut(**data))

    return result

async def get_by_id(task_id: str) -> TaskDetailOut:

    row = await db_service.fetch_one(
        """
        SELECT 
            t.*,
            p.display_name AS owner_name,
            CASE
                WHEN t.planned_due < CURRENT_DATE AND t.status != 'Completed'
                    THEN 'Critical'
                WHEN t.status IN ('Blocked', 'On Hold')
                    THEN 'At Risk'
                ELSE 'On Track'
            END AS situation
        FROM tasks t
        LEFT JOIN people p ON p.person_id = t.owner_id
        WHERE t.task_id = $1
        """,
        task_id,
    )

    if not row:
        raise ValueError("Task not found")

    deps = await db_service.fetch_all(
        """
        SELECT *
        FROM dependencies
        WHERE predecessor_task_id = $1
           OR successor_task_id = $1
        """,
        task_id,
    )

    return TaskDetailOut(
        **dict(row),
        dependencies=deps,
        ai_insights=None,
        change_log=None,
    )

async def create(data: TaskCreate):
    row = await db_service.fetch_one(
        """
        INSERT INTO tasks (
            task_title, project_id, owner_id, discipline,
            priority, planned_start, planned_due,
            status, percent_complete
        )
        VALUES (
            $1, $2, $3, $4,
            $5, $6, $7,
            'Not Started', 0
        )
        RETURNING *
        """,
        data.task_title,
        data.project_id,
        data.owner_id,
        data.discipline,
        data.priority,
        data.planned_start,
        data.planned_due,
    )

    if not row:
        raise Exception("Task creation failed")

    task = dict(row)

    # 1. owner enrichment
    person = await project_service.get_by_person_id(task["owner_id"])
    task["owner_name"] = person["display_name"]
    # 2. IMPORTANT: normalize enum fields (FIX ERROR KAMU)
    task["priority"] = TaskPriority(task["priority"])
    task["status"] = TaskStatus(task["status"])

    # 3. ensure numeric type
    task["percent_complete"] = int(task["percent_complete"])

    # 4. return (NO situation here)
    return TaskCreateOut(**task)

async def import_tasks_csv(file: UploadFile):
    # 1. Validasi Tipe File
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Hanya file CSV yang diizinkan.")

    content = await file.read()
    decoded = content.decode("utf-8")

    reader = csv.DictReader(StringIO(decoded))
    rows = list(reader)

    if not rows:
        raise HTTPException(status_code=400, detail="File CSV kosong.")

    # 2. Ambil semua owner_id (unik) yang ada di CSV
    owner_ids = list({r["owner_id"] for r in rows if r.get("owner_id")})

    # 3. PERBAIKAN: Tarik data pemilik berdasarkan person_id, bukan owner_id
    owners = await db_service.fetch_all(
        """
        SELECT person_id, display_name
        FROM people
        WHERE person_id = ANY($1)
        """,
        owner_ids,
    )

    # 4. Buat dictionary untuk mapping ID ke Nama
    owner_map = {o["person_id"]: o["display_name"] for o in owners}

    # =========================================================
    # PREPARE BULK INSERT
    # =========================================================
    params = []
    values_placeholders = []
    param_index = 1 # PostgreSQL param index dimulai dari 1

    for r in rows:
        # PERBAIKAN: Buat indeks placeholder yang dinamis ($1,$2,$3... lalu $8,$9,$10...)
        placeholders = f"(${param_index}, ${param_index+1}, ${param_index+2}, ${param_index+3}, ${param_index+4}, ${param_index+5}, ${param_index+6}, 'Not Started', 0)"
        values_placeholders.append(placeholders)
        
        # Tambahkan nilai ke params secara berurutan
        params.extend([
            r["task_title"],
            r["project_id"],
            r["owner_id"],
            r.get("discipline"),
            r.get("priority"),
            date.fromisoformat(r["planned_start"]) if r.get("planned_start") else None,
            date.fromisoformat(r["planned_due"]) if r.get("planned_due") else None,
        ])
        
        # Karena kita memasukkan 7 variabel per baris, naikkan index sebanyak 7
        param_index += 7

    # 5. Eksekusi Bulk Insert
    query = f"""
    INSERT INTO tasks (
        task_title, project_id, owner_id, discipline,
        priority, planned_start, planned_due,
        status, percent_complete
    )
    VALUES {",".join(values_placeholders)}
    RETURNING *
    """

    inserted_rows = await db_service.fetch_all(query, *params)

    # =========================================================
    # FORMAT OUTPUT RESPONSE
    # =========================================================
    result = []

    for r in inserted_rows:
        task = dict(r)

        # PERBAIKAN: Gunakan owner_map untuk efisiensi (menghindari N+1 Query)
        # Daripada memanggil project_service.get_by_id berulang kali di dalam loop
        task["owner_name"] = owner_map.get(task["owner_id"], "Unknown Owner")

        # Parsing tipe data Enum jika diperlukan oleh Pydantic/FastAPI
        # Pastikan TaskPriority dan TaskStatus sudah diimport
        task["priority"] = TaskPriority(task["priority"])
        task["status"] = TaskStatus(task["status"])
        task["percent_complete"] = int(task["percent_complete"])

        result.append(TaskCreateOut(**task))

    return result

async def update(session=None, task_id: str = None, data: TaskUpdate = None):
    fields = {k: v for k, v in data.dict().items() if v is not None}

    if not fields:
        return await get_by_id(task_id)

    set_clauses = []
    params = []
    
    # Merakit $1, $2 dst secara dinamis
    for i, (k, v) in enumerate(fields.items(), start=1):
        set_clauses.append(f"{k}=${i}")
        params.append(v)

    # Tambahkan ID di akhir array params
    params.append(task_id)
    set_clause_str = ", ".join(set_clauses)
    
    query = f"UPDATE tasks SET {set_clause_str} WHERE id=${len(params)}"

    await db_service.execute(query, *params)

    return await get_by_id(None, task_id)


# ----------------------------
# Mutation (post-approval)
# ----------------------------

async def apply_approved_change(session, task_id: str, proposed_changes=None):
    changes = proposed_changes or {}

    if not changes:
        return

    set_clauses = []
    params = []
    
    for i, (k, v) in enumerate(changes.items(), start=1):
        set_clauses.append(f"{k}=${i}")
        params.append(v)

    params.append(task_id)
    set_clause_str = ", ".join(set_clauses)

    await db_service.execute(
        f"UPDATE tasks SET {set_clause_str} WHERE id=${len(params)}",
        *params,
    )

    task = await db_service.fetch_one(
        "SELECT * FROM tasks WHERE id=$1",
        task_id,
    )

    await db_service.execute(
        "DELETE FROM snapshots WHERE task_id=$1 AND snapshot_type='current'",
        task_id,
    )

    # Catatan: asyncpg mungkin membutuhkan json.dumps() untuk field JSON/JSONB
    # Jika field_values bertipe JSONB, pass string JSON-nya.
    await db_service.execute(
        """
        INSERT INTO snapshots (task_id, snapshot_type, snapshot_date, field_values)
        VALUES ($1, 'current', $2, $3)
        """,
        task_id, datetime.utcnow().date(), json.dumps(dict(task)),
    )

    await db_service.execute(
        """
        INSERT INTO change_log (task_id, change_type, created_at, description)
        VALUES ($1, 'update', $2, $3)
        """,
        task_id,
        datetime.utcnow(),
        f"Task {task_id} fields updated after approval",
    )

    await vector_service.index_tasks([dict(task)])


# ----------------------------
# Risk & Situation
# ----------------------------

# def compute_situation(task) -> SituationBadge:
#     today = date.today()

#     if task.get("planned_due") and task["planned_due"] < today and task.get("status") != "Completed":
#         return SituationBadge.CRITICAL

#     if task.get("status") in ("Blocked", "On Hold"):
#         return SituationBadge.AT_RISK

#     return SituationBadge.ON_TRACK


async def get_risk_insight(task, session) -> str:
    comms = await vector_service.search_comms(
        query=task["task_title"] if isinstance(task, dict) else task.task_title,
        project_id=task["project_id"] if isinstance(task, dict) else task.project_id,
    )

    reasons = [c.get("content", "") for c in comms]

    return await llm_service.generate_risk_reason(
        task=dict(task),
        overdue_days=0,
        downstream_count=0,
        comms_signals=reasons,
    )


# ----------------------------
# Metrics
# ----------------------------

async def compute_workload(
    person_id: str,
    dependency_graph,
    downstream_count_map,
    session=None,
) -> WorkloadLevel:

    tasks = await db_service.fetch_all(
        """
        SELECT
            task_id,
            priority,
            planned_due
        FROM tasks
        WHERE owner_id=$1
        """,
        person_id,
    )

    if not tasks:
        return WorkloadLevel.LOW

    today = date.today()

    priority_map = {
        "Low": 1,
        "Medium": 2,
        "High": 3,
    }

    score = 0

    for t in tasks:

        overdue = (
            20
            if t["planned_due"]
            and t["planned_due"] < today
            else 0
        )

        priority_score = priority_map.get(
            t["priority"],
            1,
        )

        downstream_count = downstream_count_map.get(
            t["task_id"],
            0,
        )

        score += (
            overdue
            + (priority_score * 10)
            + (downstream_count * 3)
        )

    avg = score / len(tasks)

    if avg > 80:
        return WorkloadLevel.OVERLOADED

    if avg > 50:
        return WorkloadLevel.HIGH

    if avg > 25:
        return WorkloadLevel.MEDIUM

    return WorkloadLevel.LOW

async def compute_active_tasks(project_id: str, session=None) -> int:
    count = await db_service.fetch_val(
        "SELECT COUNT(*) FROM tasks WHERE project_id=$1 AND status != 'Completed'",
        project_id,
    )
    return int(count or 0)

async def list_projects_by_person(person_id: str) -> list[ProjectMini]:

    rows = await db_service.fetch_all(
        """
        SELECT
            p.project_id,
            p.project_name
        FROM project_members pm
        JOIN projects p
            ON p.project_id = pm.project_id
        WHERE pm.person_id = $1
        """,
        person_id,
    )

    return [
        ProjectMini(
            project_id=r["project_id"],
            project_name=r["project_name"],
        )
        for r in rows
    ]
    
async def compute_health_score(project_id: str, session=None) -> int:
    total = await db_service.fetch_val(
        "SELECT COUNT(*) FROM tasks WHERE project_id=$1",
        project_id,
    ) or 1

    on_time = await db_service.fetch_val(
        "SELECT COUNT(*) FROM tasks WHERE project_id=$1 AND status='Completed'",
        project_id,
    ) or 0

    overdue = await count_overdue(None, project_id)
    at_risk = await count_at_risk(None, project_id)

    approval_total = await db_service.fetch_val("SELECT COUNT(*) FROM approvals") or 1
    approval_rejected = await db_service.fetch_val(
        "SELECT COUNT(*) FROM approvals WHERE review_status='Rejected'"
    ) or 0

    approval_rate = 1 - (approval_rejected / approval_total)

    score = (
        (on_time / total) * 0.4
        + (1 - overdue / total) * 0.3
        + (1 - at_risk / total) * 0.2
        + (approval_rate * 0.1)
    ) * 100

    return round(score)


async def get_dashboard_metrics(session=None) -> MetricCards:
    plan_health = await compute_health_score("GLOBAL", None)
    pending = await approval_service.count_pending(None)
    at_risk = await count_at_risk(None)
    overdue = await count_overdue(None)

    return MetricCards(
        plan_health_score=plan_health,
        pending_approvals=pending,
        at_risk_tasks=at_risk,
        overdue_tasks=overdue,
    )


async def count_at_risk(session=None, project_id=None) -> int:
    q = "SELECT COUNT(*) FROM tasks WHERE status IN ('Blocked','On Hold')"
    params = []

    if project_id:
        params.append(project_id)
        q += " AND project_id=$1"

    return int(await db_service.fetch_val(q, *params) or 0)


async def count_overdue(session=None, project_id=None) -> int:
    q = "SELECT COUNT(*) FROM tasks WHERE planned_due < CURRENT_DATE AND status!='Completed'"
    params = []

    if project_id:
        params.append(project_id)
        q += " AND project_id=$1"

    return int(await db_service.fetch_val(q, *params) or 0)