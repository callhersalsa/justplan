from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status

from app.services import approval_service, db_service
from app.schemas.approval import (
    ApprovalFilter,
    ApprovalListItem,
    ApprovalCardOut,
    ApprovalApproveRequest,
    ApprovalRejectRequest,
)
from app.schemas.approval import ImpactSummary
from app.schemas.data_source import DataSourceDetailOut
from app.schemas.chatbot import ClarificationListItem, ClarificationDetailOut

router = APIRouter(prefix="/approvals", tags=["Approvals"])


@router.get("/", response_model=list[ApprovalListItem])
async def list_approvals(filters: ApprovalFilter = Depends()):
    return await approval_service.get_all(**filters.dict())


@router.get("/{approval_id}", response_model=ApprovalCardOut)
async def get_approval_detail(approval_id: str):
    try:
        return await approval_service.get_by_id(approval_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/count/pending")
async def count_pending():
    return {"pending": await approval_service.count_pending()}


@router.post("/{approval_id}/approve", response_model=ApprovalCardOut)
async def approve_card(
    approval_id: str,
    data: ApprovalApproveRequest,
    background_tasks: BackgroundTasks,
):
    reviewer_id = "pm_user_01"

    async def run_approval():
        await approval_service.approve(approval_id, reviewer_id, data.note)

    background_tasks.add_task(run_approval)

    return await approval_service.get_by_id(approval_id)


@router.post("/{approval_id}/reject", response_model=ApprovalCardOut)
async def reject_card(
    approval_id: str,
    data: ApprovalRejectRequest,
):
    reviewer_id = "pm_user_01"
    try:
        await approval_service.reject(approval_id, reviewer_id, data.reason)
        return await approval_service.get_by_id(approval_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{approval_id}/simulate", response_model=ImpactSummary)
async def simulate_impact(approval_id: str):
    return await approval_service.simulate_impact(approval_id)


@router.get("/{approval_id}/sources", response_model=list[DataSourceDetailOut])
async def get_approval_sources(approval_id: str):
    try:
        return await approval_service.get_sources(approval_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{approval_id}/clarifications", response_model=list[ClarificationListItem])
async def get_clarifications(approval_id: str):
    rows = await db_service.fetch_all(
        """
        SELECT *
        FROM clarifications
        WHERE approval_id = $1
        ORDER BY created_at DESC
        """,
        approval_id,
    )

    if not rows:
        raise HTTPException(status_code=404, detail="No clarifications found")

    return [ClarificationListItem(**r) for r in rows]