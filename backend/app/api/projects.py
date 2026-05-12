from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from fastapi import UploadFile, File


from app.services import llm_service, project_service, task_service, db_service
from app.schemas.project import ProjectCreate, ProjectCardOut, ProjectDetailOut, ProjectFilter
from app.schemas.change_log import ChangeLogOut

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.get("/projectsinfo")
async def get_projects_info():
    try:
        return await db_service.fetch_all("SELECT project_id, project_name FROM projects")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# =========================================================
# LIST PROJECTS
# =========================================================

@router.get("/", response_model=List[ProjectCardOut])
async def list_projects(
    status: str | None = None,
    region: str | None = None,
    contract_type: str | None = None
):
    try:
        return await project_service.get_all(
                status=status,
                region=region,
                contract_type=contract_type,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# =========================================================
# CREATE PROJECT
# =========================================================

@router.post("/", response_model=ProjectCardOut, status_code=status.HTTP_201_CREATED)
async def create_project(data: ProjectCreate):
    try:
        # We REMOVE project_id from here. 
        # Postgres will generate 'PRJxxx' automatically on the server side.
        return await project_service.create(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/import")
async def import_projects(
    file: UploadFile = File(...)
):
    try:

        return await project_service.import_projects_csv(
            file
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

#=========================================================
#GET PROJECT DETAIL
#=========================================================

@router.get("/{project_id}", response_model=ProjectDetailOut)
async def get_project_detail(project_id: str):
    try:
        project = await db_service.fetch_one(
            "SELECT * FROM projects WHERE project_id = $1",
            project_id,
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        return project

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# # =========================================================
# # UPDATE PROJECT
# # =========================================================

# @router.patch("/{project_id}", response_model=ProjectCardOut)
# async def update_project(project_id: str, data: dict):
#     try:
#         fields = {k: v for k, v in data.items() if v is not None}

#         if not fields:
#             return await db_service.fetch_one(
#                 "SELECT * FROM projects WHERE project_id = $1",
#                 project_id,
#             )

#         set_clause = ", ".join([f"{k} = ${i+2}" for i, k in enumerate(fields.keys())])

#         await db_service.execute(
#             f"""
#             UPDATE projects
#             SET {set_clause}
#             WHERE project_id = $1
#             """,
#             project_id,
#             *fields.values(),
#         )

#         return await db_service.fetch_one(
#             "SELECT * FROM projects WHERE project_id = $1",
#             project_id,
#         )

#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# # =========================================================
# # DELETE PROJECT
# # =========================================================

# @router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_project(project_id: str):
#     try:
#         project = await db_service.fetch_one(
#             "SELECT * FROM projects WHERE project_id = $1",
#             project_id,
#         )

#         if not project:
#             raise HTTPException(status_code=404, detail="Project not found")

#         await db_service.execute(
#             "DELETE FROM projects WHERE project_id = $1",
#             project_id,
#         )

#         return None

#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# MEMBERS
# =========================================================

@router.get("/{project_id}/members")
async def list_members(project_id: str):
    try:
        return await db_service.fetch_all(
            "SELECT * FROM project_members WHERE project_id = $1",
            project_id,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# @router.post("/{project_id}/members", status_code=status.HTTP_201_CREATED)
# async def add_member(project_id: str, person_id: str):
#     try:
#         await db_service.execute(
#             """
#             INSERT INTO project_members (project_id, person_id)
#             VALUES ($1, $2)
#             """,
#             project_id,
#             person_id,
#         )
#         return {"message": "Member added"}

#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# @router.delete("/{project_id}/members/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def remove_member(project_id: str, person_id: str):
#     try:
#         await db_service.execute(
#             """
#             DELETE FROM project_members
#             WHERE project_id = $1 AND person_id = $2
#             """,
#             project_id,
#             person_id,
#         )
#         return None

#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# CHANGE LOG
# =========================================================

@router.get("/{project_id}/change-log", response_model=List[ChangeLogOut])
async def get_change_log(project_id: str):
    try:
        return await db_service.fetch_all(
            """
            SELECT *
            FROM change_log
            WHERE project_id = $1
            ORDER BY changed_at DESC
            """,
            project_id,
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# HEALTH
# =========================================================

@router.get("/{project_id}/health")
async def get_health(project_id: str):
    try:
        health_score = await task_service.compute_health_score(
            project_id,
            db_service,
        )
        return {"health_score": health_score, "status": "ok"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))