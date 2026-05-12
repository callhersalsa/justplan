from fastapi import FastAPI

from app.api import (
    projects,
    tasks,
    people,
    approvals,
    ingestion,
    chatbot,
    dashboard,
    snapshots,
    dependencies,
)


def register_routers(app: FastAPI) -> None:
    app.include_router(projects.router, prefix="/api")
    app.include_router(tasks.router, prefix="/api")
    app.include_router(people.router, prefix="/api")
    app.include_router(approvals.router, prefix="/api")
    app.include_router(ingestion.router, prefix="/api")
    app.include_router(chatbot.router, prefix="/api")
    app.include_router(dashboard.router, prefix="/api/dashboard")
    app.include_router(snapshots.router, prefix="/api/snapshots")
    app.include_router(dependencies.router, prefix="/api/dependencies")