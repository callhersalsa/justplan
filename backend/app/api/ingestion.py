from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from typing import List, Optional
from datetime import datetime

from app.services import ingestion_service, blob_service, approval_service, db_service

from app.schemas.extraction import IngestionRequest, IngestionResponse
from app.schemas.data_source import DataSourceListItem

router = APIRouter(prefix="/ingestion", tags=["Ingestion"])


# =========================================================
# TEXT INGESTION
# =========================================================

@router.post("/text", response_model=IngestionResponse)
async def ingest_text(data: IngestionRequest):
    try:
        result = await ingestion_service.process_source(
            data.source_type,
            data.project_id,
            data.content,
            data.sender,
            data.timestamp or datetime.utcnow(),
            db_service,
        )

        pending_count = await approval_service.count_pending(db_service)
        result.message = f"Ingestion completed. {pending_count} approvals pending."

        return result

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# FILE INGESTION
# =========================================================

@router.post("/file", response_model=IngestionResponse)
async def ingest_file(
    file: UploadFile = File(...),
    project_id: str = Form(...),
    source_type: str = Form(...),
    sender: Optional[str] = Form(None),
    timestamp: Optional[datetime] = Form(None),
):
    try:
        blob_url = await blob_service.upload_file(file, project_id)
        raw_text = await blob_service.download_as_text(blob_url)

        result = await ingestion_service.process_source(
            source_type,
            project_id,
            raw_text,
            sender,
            timestamp or datetime.utcnow(),
            db_service,
        )

        pending_count = await approval_service.count_pending(db_service)
        result.message = f"File processed successfully. {pending_count} approvals pending."

        return result

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File ingestion failed: {e}")


# =========================================================
# BATCH INGESTION
# =========================================================

@router.post("/batch")
async def ingest_batch(batch: List[IngestionRequest]):
    total = queued = held = failed = 0

    try:
        for item in batch:
            total += 1
            try:
                await ingestion_service.process_source(
                    item.source_type,
                    item.project_id,
                    item.content,
                    item.sender,
                    item.timestamp or datetime.utcnow(),
                    db_service,
                )
                queued += 1
            except Exception:
                failed += 1
                continue

        pending = await approval_service.count_pending(db_service)

        return {
            "total": total,
            "queued": queued,
            "held": held,
            "failed": failed,
            "pending": pending,
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Batch ingestion failed: {e}")


# =========================================================
# SOURCES LIST
# =========================================================

@router.get("/sources", response_model=List[DataSourceListItem])
async def list_sources(
    source_type: str,  # email | chat | meeting (WAJIB sesuai tab UI)
    search: str | None = None,
):
    try:
        return await ingestion_service.get_sources(
            conn=db_service,
            source_type=source_type,
            search=search,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
# =========================================================
# SOURCE DETAIL
# =========================================================

@router.get("/sources/{source_id}")
async def get_source_detail(source_id: str):
    try:
        detail = await ingestion_service.get_source_by_id(source_id)

        if not detail:
            raise HTTPException(status_code=404, detail="Source not found")

        return detail

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# =========================================================
# ADD SOURCE
# =========================================================
def normalize_source(source_type: str, payload: dict):
    if source_type == "email":
        return {
            "table": "emails",
            "data": {
                "email_id": payload["id"],
                "sender_id": payload["sender"],
                "sent_at": payload["time"],
                "subject": payload["subject"],
                "body": payload["content"],
            },
        }

    if source_type == "chat":
        return {
            "table": "chat_messages",
            "data": {
                "chat_id": payload["id"],
                "sender_id": payload["sender"],
                "timestamp": payload["time"],
                "channel": payload["channel"],
                "message": payload["content"],
                "reply_to_id": payload.get("reply_to_id"),
                "message_type": "message",
            },
        }

    if source_type == "meeting":
        return {
            "table": "meeting_notes",
            "data": {
                "meeting_id": payload["id"],
                "attendees": payload["attendees"],
                "meeting_datetime": payload["time"],
                "title": payload["title"],
                "notes_text": payload["content"],
            },
        }

    raise ValueError("Unknown source type")

async def ingest_source(source_type: str, payload: dict):
    normalized = normalize_source(source_type, payload)

    table = normalized["table"]
    data = normalized["data"]

    columns = ", ".join(data.keys())
    values = ", ".join([f"${i+1}" for i in range(len(data))])

    query = f"""
    INSERT INTO {table} ({columns})
    VALUES ({values})
    """

    await execute(query, *data.values())

    return True

# =========================================================
# DELETE SOURCE
# =========================================================

@router.delete("/sources/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(source_id: str):
    try:
        success = await ingestion_service.delete_source(db_service, source_id)

        if not success:
            raise HTTPException(
                status_code=404,
                detail="Source not found or could not be deleted",
            )

        return None

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))