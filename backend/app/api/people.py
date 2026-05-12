from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import UploadFile, File
from typing import List

from app.services import project_service, task_service, db_service
from app.schemas.person import PersonCreate, PersonOut
from app.schemas.task import TaskOut
from app.schemas.common import WorkloadLevel

import csv
import io

router = APIRouter(prefix="/people", tags=["People"])

@router.get("/usersinfo")
async def get_users():
    try:
        return await db_service.fetch_all("SELECT person_id, display_name FROM people")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# =========================================================
# LIST PEOPLE
# =========================================================

@router.get("/", response_model=List[PersonOut])
async def list_people(
    workload_level: str | None = None,
    discipline: str | None = None,
    region: str | None = None,
    project_id: str | None = None,
):
    try:

        return await project_service.get_people(
            workload_level=workload_level,
            discipline=discipline,
            region=region,
            project_id=project_id,
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

# =========================================================
# CREATE PERSON
# =========================================================

@router.post("/", response_model=PersonOut)
async def create_person(data: PersonCreate):
    try:

        return await project_service.create_person(data)

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
        
@router.post("/import")
async def import_people(
    file: UploadFile = File(...)
):
    try:

        return await project_service.import_people_csv(
            file
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
            
# =========================================================
# GET PERSON
# =========================================================

@router.get("/{person_id}", response_model=PersonOut)
async def get_person(person_id: str):
    try:
        row = await db_service.fetch_one(
            "SELECT * FROM people WHERE person_id = $1",
            person_id,
        )

        if not row:
            raise HTTPException(status_code=404, detail="Person not found")

        return row

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# UPDATE PERSON
# =========================================================

# @router.patch("/{person_id}", response_model=PersonOut)
# async def update_person(person_id: str, data: dict):
#     try:
#         fields = {k: v for k, v in data.items() if v is not None}

#         if not fields:
#             return await db_service.fetch_one(
#                 "SELECT * FROM people WHERE person_id = $1",
#                 person_id,
#             )

#         set_clause = ", ".join([f"{k} = ${i+2}" for i, k in enumerate(fields.keys())])

#         await db_service.execute(
#             f"""
#             UPDATE people
#             SET {set_clause}
#             WHERE person_id = $1
#             """,
#             person_id,
#             *fields.values(),
#         )

#         return await db_service.fetch_one(
#             "SELECT * FROM people WHERE person_id = $1",
#             person_id,
#         )

#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# DELETE PERSON
# =========================================================

# @router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_person(person_id: str):
#     try:
#         row = await db_service.fetch_one(
#             "SELECT * FROM people WHERE person_id = $1",
#             person_id,
#         )

#         if not row:
#             raise HTTPException(status_code=404, detail="Person not found")

#         await db_service.execute(
#             "DELETE FROM people WHERE person_id = $1",
#             person_id,
#         )

#         return None

#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# TASKS
# =========================================================

# @router.get("/{person_id}/tasks", response_model=List[TaskOut])
# async def get_person_tasks(person_id: str):
#     try:
#         return await task_service.get_all(
#             db_service,
#             owner_id=person_id,
#         )

#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# # =========================================================
# # WORKLOAD
# # =========================================================

# @router.get("/{person_id}/workload", response_model=WorkloadLevel)
# async def get_person_workload(person_id: str):
#     try:
#         return await task_service.compute_workload(
#             person_id,
#             db_service,
#         )

#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))