from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from app.services import db_service
from app.models import Task, Snapshot
from app.schemas.snapshot import SnapshotOut, SnapshotComparisonOut
from app.agents import change_detection

router = APIRouter(prefix="/snapshots", tags=["Snapshots"])


# =========================================================
# TASK SNAPSHOTS
# =========================================================

@router.get("/task/{task_id}", response_model=List[SnapshotOut])
async def get_task_snapshots(task_id: str):
    try:
        rows = await db_service.fetch_all(
            """
            SELECT *
            FROM snapshots
            WHERE task_id = $1
            ORDER BY created_at DESC
            """,
            task_id,
        )

        if not rows:
            raise HTTPException(status_code=404, detail="No snapshots found for this task")

        return rows

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# TASK DIFF
# =========================================================

@router.get("/task/{task_id}/diff", response_model=SnapshotComparisonOut)
async def get_task_diff(task_id: str):
    try:
        task = await db_service.fetch_one(
            "SELECT * FROM tasks WHERE task_id = $1",
            task_id,
        )

        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        comparison = await change_detection.get_snapshot_diff(
            task_id,
            db_service,
        )

        if not comparison:
            raise HTTPException(
                status_code=404,
                detail="Snapshots unavailable for comparison",
            )

        return comparison

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# PROJECT SNAPSHOTS
# =========================================================

@router.get("/project/{project_id}", response_model=List[SnapshotOut])
async def get_project_snapshots(project_id: str):
    try:
        rows = await db_service.fetch_all(
            """
            SELECT s.*
            FROM snapshots s
            JOIN tasks t ON t.task_id = s.task_id
            WHERE t.project_id = $1
            ORDER BY s.created_at DESC
            """,
            project_id,
        )

        if not rows:
            raise HTTPException(
                status_code=404,
                detail="No snapshots found for this project",
            )

        return rows

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# BASELINE SNAPSHOT
# =========================================================

@router.post("/task/{task_id}/baseline", response_model=SnapshotOut, status_code=status.HTTP_201_CREATED)
async def create_baseline_snapshot(task_id: str):
    try:
        task = await db_service.fetch_one(
            "SELECT * FROM tasks WHERE task_id = $1",
            task_id,
        )

        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        existing = await db_service.fetch_one(
            """
            SELECT * FROM snapshots
            WHERE task_id = $1 AND snapshot_type = 'baseline'
            """,
            task_id,
        )

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Baseline already exists for this task",
            )

        snapshot = await db_service.execute_returning(
            """
            INSERT INTO snapshots (
                task_id,
                project_id,
                owner_id,
                task_title,
                discipline,
                planned_start,
                planned_due,
                status,
                percent_complete,
                priority,
                notes,
                snapshot_type,
                created_at
            )
            VALUES (
                $1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,'baseline',NOW()
            )
            RETURNING *
            """,
            task["task_id"],
            task["project_id"],
            task.get("owner_id"),
            task.get("title"),
            task.get("discipline"),
            task.get("planned_start"),
            task.get("planned_due"),
            task.get("status"),
            task.get("percent_complete", 0),
            task.get("priority"),
            task.get("notes"),
        )

        return snapshot

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))