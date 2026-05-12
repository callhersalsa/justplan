from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import uuid

from app.api.router import register_routers
from app.config import get_settings
from app.models.setup import init_tables
from app.services import (
    db_service,
    vector_service,
    llm_service,
    blob_service,
    search_service,
)
from app.utils.logging import get_agent_logger, log_exception

settings = get_settings()

app = FastAPI(
    title="JustPlan API Backend",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

logger = get_agent_logger("system")


# ==============================================================
# MIDDLEWARE CONFIGURATION
# ==============================================================

origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "https://justplan.app",
    getattr(settings, "FRONTEND_URL", None),
]

origins = [o for o in origins if o]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id_logger(request: Request, call_next):
    request_id = str(uuid.uuid4())

    logger.info(
        f"Incoming request {request.method} "
        f"{request.url} | Request-ID: {request_id}"
    )

    try:
        response = await call_next(request)

    except Exception as e:
        log_exception(
            e,
            {
                "request_id": request_id,
                "url": str(request.url),
            },
        )
        raise

    response.headers["X-Request-ID"] = request_id

    logger.info(
        f"Completed {request.method} "
        f"{request.url} | Request-ID: {request_id} "
        f"| Status: {response.status_code}"
    )

    return response


# ==============================================================
# ROUTERS
# ==============================================================

register_routers(app)


# ==============================================================
# STARTUP EVENT
# ==============================================================

@app.on_event("startup")
async def on_startup():
    logger.info("Starting JustPlan API backend...")

    try:
        # Initialize database schema
        await init_tables()
        logger.info("Database schema synchronized.")

        # Verify DB connection
        await db_service.open_db()
        logger.info("Database connectivity verified.")

        # Initialize LLM
        llm_service.initialize_client()
        logger.info("LLM initialized.")

        # Create vector indexes
        result = vector_service.ensure_indexes_exist()

        # Support async or sync method
        if hasattr(result, "__await__"):
            await result

        logger.info(
            "Azure Search indexes and semantic configurations initialized."
        )

        # Warmup vector search
        await vector_service.warm_up()
        logger.info("Vector search index warmed up.")

    except Exception as e:
        log_exception(e, {"phase": "startup"})
        raise


# ==============================================================
# SHUTDOWN EVENT
# ==============================================================

@app.on_event("shutdown")
async def on_shutdown():
    logger.info("Shutting down JustPlan API backend...")

    try:
        # Database
        if hasattr(db_service, "close_connections"):
            result = db_service.close_connections()

            if hasattr(result, "__await__"):
                await result

        # LLM
        if hasattr(llm_service, "close_client"):
            result = llm_service.close_client()

            if hasattr(result, "__await__"):
                await result

        # Blob storage
        if hasattr(blob_service, "close_connections"):
            result = blob_service.close_connections()

            if hasattr(result, "__await__"):
                await result

        # Search service
        if hasattr(search_service, "close_connections"):
            result = search_service.close_connections()

            if hasattr(result, "__await__"):
                await result

        # Vector service
        if hasattr(vector_service, "close_connections"):
            result = vector_service.close_connections()

            if hasattr(result, "__await__"):
                await result

        logger.info("All service clients closed gracefully.")

    except Exception as e:
        log_exception(e, {"phase": "shutdown"})


# ==============================================================
# EXCEPTION HANDLERS
# ==============================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log_exception(
        exc,
        {
            "url": str(request.url),
            "method": request.method,
        },
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal error occurred.",
            "error": str(exc),
            "path": str(request.url),
        },
    )


# ==============================================================
# HEALTH CHECK
# ==============================================================

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "JustPlan API backend operational.",
    }


# ==============================================================
# LOCAL DEV ENTRYPOINT
# ==============================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=7000,
        reload=True,
    )