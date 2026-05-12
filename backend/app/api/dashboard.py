from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from datetime import datetime
from tempfile import NamedTemporaryFile
from typing import List

from app.services import db_service, task_service, approval_service, project_service
from app.agents import priority_risk
from app.schemas.dashboard import (
    DashboardFilter,
    DashboardOut,
    MetricCards,
    ProjectHealthBar,
    TopRiskItem,
    AgentActivityEntry,
    RequiresActionItem,
    UpcomingDeadline,
)

from docx import Document

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


# =========================================================
# REPORT GENERATION
# =========================================================

def _generate_weekly_report(session, filters: DashboardFilter) -> str:
    doc = Document()
    doc.add_heading("Weekly Project Dashboard Report", level=1)

    metrics = task_service.get_dashboard_metrics(session)
    doc.add_heading("Metrics", level=2)
    for field, value in metrics.model_dump().items():
        doc.add_paragraph(f"{field}: {value}")

    project_health = [
        f"{p.project_id}: {task_service.compute_health_score(p.project_id, session)}"
        for p in project_service.get_all(session)
    ]

    doc.add_heading("Project Health", level=2)
    for line in project_health:
        doc.add_paragraph(line)

    risks = priority_risk.get_top_risks(None, session)
    doc.add_heading("Top Risks", level=2)
    for r in risks:
        doc.add_paragraph(f"{r.title} - {r.risk_level}")

    activities = approval_service.get_recent(session, limit=20)
    doc.add_heading("Recent Activities", level=2)
    for a in activities:
        doc.add_paragraph(f"{a.approval_id}: {a.review_status}")

    # NO ORM session.query usage — asyncpg-safe replacement
    deadlines = task_service.get_all(
        session,
        status=None,
    )

    upcoming = sorted(
        [t for t in deadlines if t.get("status") != "Done" and t.get("planned_due")],
        key=lambda x: x["planned_due"],
    )[:3]

    doc.add_heading("Upcoming Deadlines", level=2)
    for d in upcoming:
        doc.add_paragraph(f"{d.get('task_title')} — Due {d.get('planned_due')}")

    tmp = NamedTemporaryFile(delete=False, suffix=".docx")
    doc.save(tmp.name)
    return tmp.name


# =========================================================
# DASHBOARD MAIN
# =========================================================

@router.get("/", response_model=DashboardOut)
async def get_full_dashboard(
    filters: DashboardFilter = Depends(),
):
    try:
        session = db_service  # asyncpg service, not SQLAlchemy session

        metrics = task_service.get_dashboard_metrics(session)

        projects = project_service.get_all(session)

        project_health = [
            ProjectHealthBar(
                project_id=p["project_id"],
                health=task_service.compute_health_score(p["project_id"], session),
            )
            for p in projects
        ]

        top_risks = priority_risk.get_top_risks(None, session)
        agent_activity = approval_service.get_recent(session, limit=20)
        requires_action = approval_service.get_recent(session, limit=5)

        all_tasks = task_service.get_all(session)
        upcoming = sorted(
            [t for t in all_tasks if t.get("status") != "Done" and t.get("planned_due")],
            key=lambda x: x["planned_due"],
        )[:3]

        return DashboardOut(
            metrics=metrics,
            project_health=project_health,
            top_risks=top_risks,
            agent_activity=agent_activity,
            requires_action=requires_action,
            upcoming_deadlines=upcoming,
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# SIMPLE ENDPOINTS
# =========================================================

@router.get("/metrics", response_model=MetricCards)
async def get_metrics():
    return task_service.get_dashboard_metrics(db_service)


@router.get("/project-health", response_model=List[ProjectHealthBar])
async def get_project_health():
    projects = project_service.get_all(db_service)
    return [
        ProjectHealthBar(
            project_id=p["project_id"],
            health=task_service.compute_health_score(p["project_id"], db_service),
        )
        for p in projects
    ]


@router.get("/top-risks", response_model=List[TopRiskItem])
async def get_top_risks():
    return priority_risk.get_top_risks(None, db_service)


@router.get("/agent-activity", response_model=List[AgentActivityEntry])
async def get_agent_activity():
    return approval_service.get_recent(db_service, limit=20)


@router.get("/requires-action", response_model=List[RequiresActionItem])
async def get_requires_action():
    return approval_service.get_recent(db_service, limit=5)


@router.get("/upcoming-deadlines", response_model=List[UpcomingDeadline])
async def get_upcoming_deadlines():
    tasks = task_service.get_all(db_service)

    upcoming = sorted(
        [t for t in tasks if t.get("status") != "Done" and t.get("planned_due")],
        key=lambda x: x["planned_due"],
    )[:3]

    return [
        UpcomingDeadline(
            task_id=t["task_id"],
            title=t["task_title"],
            due_date=t["planned_due"],
        )
        for t in upcoming
    ]


# =========================================================
# REPORT
# =========================================================

@router.get("/weekly-report")
async def get_weekly_report(filters: DashboardFilter = Depends()):
    try:
        path = _generate_weekly_report(db_service, filters)
        filename = f"weekly_dashboard_report_{datetime.utcnow().strftime('%Y%m%d')}.docx"

        return FileResponse(
            path,
            filename=filename,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {e}")