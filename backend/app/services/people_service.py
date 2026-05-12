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

async def get_users():

    rows = await conn.fetch_all(
        """
        SELECT person_id, display_name
        FROM people
        """
    )

    return [
        {
            "person_id": r["person_id"],
            "display_name": r["display_name"],
        }
        for r in rows
    ]

# PEOPLE LIST
async def get_by_person_id(person_id: str):
    return await conn.fetch_one(
        """
        SELECT *
        FROM people
        WHERE person_id = $1
        """,
        person_id,
    )
    
async def get_people(
    workload_level=None,
    discipline=None,
    region=None,
    project_id=None,
):

    query = """
    SELECT
        p.person_id,
        p.display_name,
        p.role,
        p.discipline,
        p.region,
        p.email
    FROM people p
    LEFT JOIN project_members pm
        ON p.person_id = pm.person_id
    WHERE 1=1
    """

    params = []

    if workload_level:
        query += f" AND p.workload_level = ${len(params)+1}"
        params.append(workload_level)

    if discipline:
        query += f" AND p.discipline = ${len(params)+1}"
        params.append(discipline)

    if region:
        query += f" AND p.region = ${len(params)+1}"
        params.append(region)

    if project_id:
        query += f" AND pm.project_id = ${len(params)+1}"
        params.append(project_id)


    # LOAD PEOPLE


    rows = await conn.fetch_all(query, *params)


    # LOAD ALL TASKS ONCE


    task_rows = await conn.fetch_all("""
        SELECT
            owner_id,
            priority,
            planned_due,
            status,
            task_id
        FROM tasks
    """)


    # LOAD PROJECTS ONCE


    project_rows = await conn.fetch_all("""
        SELECT
            pm.person_id,
            p.project_id,
            p.project_name
        FROM project_members pm
        JOIN projects p
            ON p.project_id = pm.project_id
    """)


    # BUILD GRAPH ONCE


    dependencies = await conn.fetch_all("""
        SELECT
            predecessor_task_id,
            successor_task_id
        FROM dependencies
    """)

    dependency_graph = graph.build_adjacency_list(
        dependencies
    )


    # DOWNSTREAM CACHE


    downstream_count_map = {}

    for t in task_rows:

        downstream_count_map[t["task_id"]] = len(
            graph.bfs_downstream(
                t["task_id"],
                dependency_graph,
            )
        )


    # GROUP TASKS BY OWNER


    tasks_by_owner = {}

    for t in task_rows:

        owner_id = t["owner_id"]

        if owner_id not in tasks_by_owner:
            tasks_by_owner[owner_id] = []

        tasks_by_owner[owner_id].append(t)


    # GROUP PROJECTS BY PERSON


    projects_by_person = {}

    for p in project_rows:

        pid = p["person_id"]

        if pid not in projects_by_person:
            projects_by_person[pid] = []

        projects_by_person[pid].append(
            ProjectMini(
                project_id=p["project_id"],
                project_name=p["project_name"],
            )
        )


    # BUILD RESPONSE


    today = date.today()

    priority_map = {
        "Low": 1,
        "Medium": 2,
        "High": 3,
    }

    result = []

    for r in rows:

        person_tasks = tasks_by_owner.get(
            r["person_id"],
            []
        )

        if not person_tasks:
            workload = WorkloadLevel.LOW
            active_task_count = 0

        else:

            score = 0

            for t in person_tasks:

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

            avg = score / len(person_tasks)

            if avg > 80:
                workload = WorkloadLevel.OVERLOADED
            elif avg > 50:
                workload = WorkloadLevel.HIGH
            elif avg > 25:
                workload = WorkloadLevel.MEDIUM
            else:
                workload = WorkloadLevel.LOW

            active_task_count = len([
                t for t in person_tasks
                if t["status"] != "Completed"
            ])

        result.append(
            PersonOut(
                person_id=r["person_id"],
                display_name=r["display_name"],
                initials="".join(
                    [n[0] for n in r["display_name"].split()]
                ).upper(),
                role=r["role"],
                discipline=r["discipline"],
                region=r["region"],
                email=r["email"],
                workload_level=workload,
                active_task_count=active_task_count,
                projects=projects_by_person.get(
                    r["person_id"],
                    []
                ),
            )
        )

    return result

# WORKLOAD CONTEXT
async def build_workload_context():

    dependencies = await conn.fetch_all("""
        SELECT
            predecessor_task_id,
            successor_task_id
        FROM dependencies
    """)

    dependency_graph = graph.build_adjacency_list(
        dependencies
    )

    all_tasks = await conn.fetch_all("""
        SELECT task_id
        FROM tasks
    """)

    downstream_count_map = {}

    for t in all_tasks:

        downstream_count_map[t["task_id"]] = len(
            graph.bfs_downstream(
                t["task_id"],
                dependency_graph,
            )
        )

    return (
        dependency_graph,
        downstream_count_map,
    )


# PERSON STATS

async def compute_person_stats(
    person_id: str,
    dependency_graph,
    downstream_count_map,
):

    workload = await task_service.compute_workload(
        person_id,
        dependency_graph,
        downstream_count_map,
    )

    active_task_count = await task_service.compute_active_tasks(
        person_id
    )

    projects = await task_service.list_projects_by_person(
        person_id
    )

    return (
        workload,
        active_task_count,
        projects,
    )


# UPDATE PERSON STATS

async def update_person_stats(person_id: str):

    (
        dependency_graph,
        downstream_count_map,
    ) = await build_workload_context()

    workload, active_task_count, projects = (
        await compute_person_stats(
            person_id,
            dependency_graph,
            downstream_count_map,
        )
    )

    await conn.execute(
        """
        UPDATE people
        SET workload_level = $1,
            active_task_count = $2
        WHERE person_id = $3
        """,
        workload,
        active_task_count,
        person_id,
    )


# CREATE PERSON

async def create_person(data: PersonCreate):

    row = await conn.execute_returning(
        """
        INSERT INTO people (
            display_name,
            role,
            discipline,
            region,
            email
        )
        VALUES ($1,$2,$3,$4,$5)
        RETURNING *
        """,
        data.display_name,
        data.role,
        data.discipline,
        data.region,
        data.email,
    )

    person_id = row["person_id"]

    (
        dependency_graph,
        downstream_count_map,
    ) = await build_workload_context()

    workload, active_task_count, projects = (
        await compute_person_stats(
            person_id,
            dependency_graph,
            downstream_count_map,
        )
    )

    await conn.execute(
        """
        UPDATE people
        SET workload_level = $1,
            active_task_count = $2
        WHERE person_id = $3
        """,
        workload,
        active_task_count,
        person_id,
    )

    return PersonOut(
        person_id=person_id,
        display_name=data.display_name,
        initials="".join(
            [n[0] for n in data.display_name.split()]
        ).upper(),
        role=data.role,
        discipline=data.discipline,
        region=data.region,
        email=data.email,
        workload_level=workload,
        active_task_count=active_task_count,
        projects=projects,
    )
