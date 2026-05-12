from fastapi import APIRouter, HTTPException, status, File, UploadFile
from datetime import date
from typing import List

from app.services import task_service, db_service
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut, TaskDetailOut, TaskCreateOut
from app.schemas.change_log import ChangeLogOut

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.get("/tasksinfo")
async def get_tasks_info():
    try:
        return await db_service.fetch_all("SELECT task_id, task_title FROM tasks")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
@router.get("/", response_model=list[TaskOut])
async def list_tasks(
    project_id: str | None = None,
    owner_id: str | None = None,
    discipline: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    situation: str | None = None,
):
    try:
        return await task_service.get_all(
            project_id=project_id,
            owner_id=owner_id,
            discipline=discipline,
            status=status,
            priority=priority,
            situation=situation,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/", response_model=TaskCreateOut, status_code=status.HTTP_201_CREATED)
async def create_task(data: TaskCreate):
    try:
        return await task_service.create(data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/import")
async def import_tasks(
    file: UploadFile = File(...)
):
    try:

        return await task_service.import_tasks_csv(
            file
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

@router.get("/{task_id}", response_model=TaskDetailOut)
async def get_task_detail(task_id: str):
    try:
        return await task_service.get_by_id(task_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.patch("/{task_id}", response_model=TaskOut)
async def update_task(task_id: str, data: TaskUpdate):
    try:
        return await task_service.update(task_id, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str):
    try:
        task = await task_service.get_by_id(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        await db_service.execute(
            "DELETE FROM tasks WHERE id=$1",
            task_id
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{task_id}/risk")
async def get_task_risk(task_id: str):
    try:
        task = await task_service.get_by_id(task_id)
        risk_text = await task_service.get_risk_insight(task)
        return {"risk_reason": risk_text}
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")


@router.get("/{task_id}/change-log", response_model=ChangeLogOut)
async def get_task_change_log(task_id: str):
    try:
        return await task_service.get_change_log(task_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))