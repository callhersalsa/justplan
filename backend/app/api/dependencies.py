from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from app.services import db_service
from app.utils import graph
from app.schemas.common import DependencyType

from pydantic import BaseModel, Field, validator

router = APIRouter(prefix="/dependencies", tags=["Dependencies"])


# =========================================================
# SCHEMAS
# =========================================================

class DependencyCreate(BaseModel):
    predecessor_task_id: str = Field(...)
    successor_task_id: str = Field(...)
    dependency_type: DependencyType

    @validator("successor_task_id")
    def no_self_dependency(cls, v, values):
        if "predecessor_task_id" in values and values["predecessor_task_id"] == v:
            raise ValueError("A task cannot depend on itself.")
        return v


class DependencyOut(BaseModel):
    dependency_id: str
    predecessor_task_id: str
    predecessor_task_title: str | None = None
    successor_task_id: str
    successor_task_title: str | None = None
    dependency_type: DependencyType


# =========================================================
# LIST
# =========================================================

@router.get("/", response_model=List[DependencyOut])
async def list_dependencies(task_id: str | None = None):
    try:
        query = "SELECT * FROM dependencies WHERE 1=1"
        params = []

        if task_id:
            query += " AND (predecessor_task_id = $1 OR successor_task_id = $1)"
            params.append(task_id)

        rows = await db_service.fetch_all(query, *params)
        return rows

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# CREATE
# =========================================================

@router.post("/", response_model=DependencyOut, status_code=status.HTTP_201_CREATED)
async def create_dependency(data: DependencyCreate):
    try:
        pred = await db_service.fetch_one(
            "SELECT * FROM tasks WHERE task_id = $1",
            data.predecessor_task_id,
        )
        succ = await db_service.fetch_one(
            "SELECT * FROM tasks WHERE task_id = $1",
            data.successor_task_id,
        )

        if not pred or not succ:
            raise HTTPException(status_code=404, detail="Both tasks must exist.")

        existing = await db_service.fetch_one(
            """
            SELECT * FROM dependencies
            WHERE predecessor_task_id = $1 AND successor_task_id = $2
            """,
            data.predecessor_task_id,
            data.successor_task_id,
        )

        if existing:
            raise HTTPException(status_code=409, detail="Dependency already exists.")

        if graph.would_create_cycle(
            data.predecessor_task_id,
            data.successor_task_id,
            db_service,
        ):
            raise HTTPException(status_code=409, detail="Circular dependency detected.")

        dep = await db_service.execute_returning(
            """
            INSERT INTO dependencies (
                predecessor_task_id,
                successor_task_id,
                dependency_type
            )
            VALUES ($1, $2, $3)
            RETURNING *
            """,
            data.predecessor_task_id,
            data.successor_task_id,
            data.dependency_type,
        )

        return dep

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# GET BY ID
# =========================================================

@router.get("/{dependency_id}", response_model=DependencyOut)
async def get_dependency(dependency_id: str):
    dep = await db_service.fetch_one(
        "SELECT * FROM dependencies WHERE dependency_id = $1",
        dependency_id,
    )

    if not dep:
        raise HTTPException(status_code=404, detail="Dependency not found.")

    return dep


# =========================================================
# UPDATE
# =========================================================

@router.patch("/{dependency_id}", response_model=DependencyOut)
async def update_dependency(dependency_id: str, data: dict):
    try:
        dep = await db_service.fetch_one(
            "SELECT * FROM dependencies WHERE dependency_id = $1",
            dependency_id,
        )

        if not dep:
            raise HTTPException(status_code=404, detail="Dependency not found.")

        if "dependency_type" in data:
            await db_service.execute(
                """
                UPDATE dependencies
                SET dependency_type = $1
                WHERE dependency_id = $2
                """,
                data["dependency_type"],
                dependency_id,
            )

        updated = await db_service.fetch_one(
            "SELECT * FROM dependencies WHERE dependency_id = $1",
            dependency_id,
        )

        return updated

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# DELETE
# =========================================================

@router.delete("/{dependency_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dependency(dependency_id: str):
    dep = await db_service.fetch_one(
        "SELECT * FROM dependencies WHERE dependency_id = $1",
        dependency_id,
    )

    if not dep:
        raise HTTPException(status_code=404, detail="Dependency not found.")

    await db_service.execute(
        "DELETE FROM dependencies WHERE dependency_id = $1",
        dependency_id,
    )


# =========================================================
# UPSTREAM / DOWNSTREAM
# =========================================================

@router.get("/task/{task_id}/upstream", response_model=List[str])
async def get_upstream(task_id: str):
    rows = await db_service.fetch_all(
        "SELECT predecessor_task_id FROM dependencies WHERE successor_task_id = $1",
        task_id,
    )
    return [r["predecessor_task_id"] for r in rows]


@router.get("/task/{task_id}/downstream", response_model=List[str])
async def get_downstream(task_id: str):
    rows = await db_service.fetch_all(
        "SELECT successor_task_id FROM dependencies WHERE predecessor_task_id = $1",
        task_id,
    )
    return [r["successor_task_id"] for r in rows]