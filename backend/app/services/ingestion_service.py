"""
Ingestion Service — orchestrates full pipeline from raw inputs to approval/clarification queues.
Asyncpg version (PostgreSQL-native, FastAPI-safe).
"""
from sqlalchemy import text
from datetime import datetime
from uuid import uuid4

from app.services import vector_service, llm_service, approval_service, db_service as conn
from app.utils import chunker, confidence
from app.schemas.extraction import ExtractedChange, IngestionResponse

from typing import Optional, List, Dict, Any    
# =========================================================
# MAIN PIPELINE
# =========================================================

async def ingest_source(
    source_type: str,
    project_id: str,
    sender_id: str | None,
    content: dict,
    conn,
):
    source_type = source_type.lower()

    # =====================================================
    # EMAIL
    # =====================================================
    if source_type == "email":
        return await conn.execute(
            """
            INSERT INTO emails (
                project_id,
                sender_id,
                receive_id,
                subject,
                body,
                sent_at
            )
            VALUES ($1,$2,$3,$4,$5,$6)
            RETURNING email_id
            """,
            project_id,
            sender_id,
            content.get("receive_id"),
            content.get("subject"),
            content.get("body"),
            content.get("timestamp", datetime.utcnow()),
        )

    # =====================================================
    # MEETING
    # =====================================================
    if source_type == "meeting":
        return await conn.execute(
            """
            INSERT INTO meeting_notes (
                project_id,
                meeting_datetime,
                title,
                attendees,
                notes_text
            )
            VALUES ($1,$2,$3,$4,$5)
            RETURNING meeting_id
            """,
            project_id,
            content.get("meeting_datetime", datetime.utcnow()),
            content.get("title"),
            content.get("attendees"),
            content.get("notes_text"),
        )

    # =====================================================
    # CHAT (THREAD LOGIC HERE)
    # =====================================================
    if source_type == "chat":

        thread_id = content.get("thread_id")

        # 🔥 kalau belum ada thread → buat thread baru
        if not thread_id:
            thread_id = await conn.fetchval(
                """
                INSERT INTO threads DEFAULT VALUES
                RETURNING thread_id
                """
            )

        return await conn.execute(
            """
            INSERT INTO chat_messages (
                thread_id,
                project_id,
                sender_id,
                channel,
                message_type,
                message,
                reply_to_id,
                timestamp
            )
            VALUES ($1,$2,$3,$4,$5,$6,$7,$8)
            RETURNING chat_id
            """,
            thread_id,
            project_id,
            sender_id,
            content.get("channel"),
            content.get("message_type", "text"),
            content.get("message"),
            content.get("reply_to_id"),
            content.get("timestamp", datetime.utcnow()),
        )

    raise ValueError(f"Unknown source_type: {source_type}")

async def get_thread_from_reply(conn, reply_to_id: str):
    """Get thread_id from parent message"""
    row = await conn.fetchrow(
        """
        SELECT thread_id
        FROM chat_messages
        WHERE chat_id = $1
        """,
        reply_to_id,
    )

    return row["thread_id"] if row else None


async def create_thread(conn):
    """Create new thread"""
    return await conn.fetchval(
        """
        INSERT INTO threads DEFAULT VALUES
        RETURNING thread_id
        """
    )


async def ingest_chat(
    conn,
    project_id: str,
    sender_id: str | None,
    content: dict,
):
    reply_to_id = content.get("reply_to_id")

    thread_id = None

    # =====================================================
    # CASE 1: has reply_to_id → try inherit thread
    # =====================================================
    if reply_to_id:
        thread_id = await get_thread_from_reply(conn, reply_to_id)

    # =====================================================
    # CASE 2: no thread found → create new
    # =====================================================
    if not thread_id:
        thread_id = await create_thread(conn)

    # =====================================================
    # INSERT MESSAGE
    # =====================================================
    return await conn.fetchval(
        """
        INSERT INTO chat_messages (
            thread_id,
            project_id,
            sender_id,
            channel,
            message_type,
            message,
            reply_to_id,
            timestamp
        )
        VALUES ($1,$2,$3,$4,$5,$6,$7,$8)
        RETURNING chat_id
        """,
        thread_id,
        project_id,
        sender_id,
        content.get("channel"),
        content.get("message_type", "text"),
        content.get("message"),
        reply_to_id,
        content.get("timestamp", datetime.utcnow()),
    )
        
async def get_source_by_id(source_id: str) -> Optional[Dict[str, Any]]:

    # =====================================================
    # EMAIL
    # =====================================================
    email = await conn.fetch_one(
        """
        SELECT
            email_id AS source_id,
            'email' AS source_type,
            sender_id AS sender,
            sent_at AS timestamp,
            subject AS subject_or_channel,
            body AS content
        FROM emails
        WHERE email_id = $1
        """,
        source_id,
    )

    if email:
        return {
            "source_id": email["source_id"],
            "source_type": "email",
            "header": {
                "from": email["sender"] or "unknown",
                "time": email["timestamp"],
                "subject": email["subject_or_channel"] or "",
            },
            "content": email["content"] or "",
        }

    # =====================================================
    # MEETING
    # =====================================================
    meeting = await conn.fetch_one(
        """
        SELECT
            meeting_id AS source_id,
            'meeting' AS source_type,
            attendees AS sender,
            meeting_datetime AS timestamp,
            title AS subject_or_channel,
            notes_text AS content
        FROM meeting_notes
        WHERE meeting_id = $1
        """,
        source_id,
    )

    if meeting:
        return {
            "source_id": meeting["source_id"],
            "source_type": "meeting",
            "header": {
                "attendees": meeting["sender"] or "",
                "time": meeting["timestamp"],
                "title": meeting["subject_or_channel"] or "",
            },
            "content": meeting["content"] or "",
        }

    # =====================================================
    # CHAT THREAD
    # =====================================================
    root = await conn.fetch_one(
        """
        SELECT *
        FROM chat_messages
        WHERE chat_id = $1
        """,
        source_id,
    )

    if not root:
        return None

    thread_rows = await conn.fetch_all(
        """
        WITH RECURSIVE thread AS (
            SELECT *
            FROM chat_messages
            WHERE chat_id = $1

            UNION ALL

            SELECT c.*
            FROM chat_messages c
            INNER JOIN thread t ON c.reply_to_id = t.chat_id
        )
        SELECT *
        FROM thread
        ORDER BY timestamp ASC
        """,
        source_id,
    )

    messages = [
        {
            "chat_id": r["chat_id"],
            "sender": r["sender_id"] or "unknown",
            "timestamp": r["timestamp"],
            "channel": r["channel"] or "",
            "message_type": r["message_type"],
            "message": r["message"] or "",
            "reply_to_id": r["reply_to_id"],
        }
        for r in thread_rows
    ]

    return {
        "source_id": source_id,
        "source_type": "chat",
        "header": {
            "channel": root["channel"],
            "time": root["timestamp"],
        },
        "messages": messages,
    }
              
              
async def process_source(
    source_type: str,
    project_id: str,
    content: str,
    sender: str,
    timestamp: datetime,
    conn,
) -> IngestionResponse:

    source_id = await _save_source(
        source_type,
        {
            "project_id": project_id,
            "content": content,
            "sender": sender,
            "timestamp": timestamp,
        },
        conn,
    )

    _index_source(source_id, source_type, content, project_id)

    chunks = _chunk_text(content, source_type)

    results = {
        "changes_found": 0,
        "items_queued": 0,
        "items_held": 0,
        "clarifications_created": 0,
    }

    for chunk in chunks:

        extracted_changes = await _extract_from_chunk(
            chunk,
            source_id,
            source_type,
            project_id,
            conn,
        )

        for change in extracted_changes:

            results["changes_found"] += 1

            score, deductions = _calculate_confidence(change, source_type)

            status = await _route_extraction(
                change,
                source_id,
                source_type,
                score,
                deductions,
                conn,
            )

            if status == "queued":
                results["items_queued"] += 1

            elif status == "held":
                results["items_held"] += 1
                results["clarifications_created"] += 1

    return IngestionResponse(
        source_id=source_id,
        agent_run_id=f"run_{datetime.utcnow().isoformat()}",
        changes_found=results["changes_found"],
        items_queued=results["items_queued"],
        items_held=results["items_held"],
        clarifications_created=results["clarifications_created"],
        message=f"{results['changes_found']} changes found. {results['items_queued']} queued. {results['items_held']} held for clarification.",
    )


# =========================================================
# SAVE SOURCE
# =========================================================

async def _save_source(source_type: str, data: dict, conn) -> str:

    source_id = str(uuid4())

    if source_type == "email":

        await conn.execute(
            """
            INSERT INTO emails (
                email_id,
                project_id,
                subject,
                body,
                sent_at
            )
            VALUES ($1,$2,$3,$4,$5)
            """,
            source_id,
            data["project_id"],
            "Imported Email",
            data["content"],
            data["timestamp"],
        )

    elif source_type == "meeting":

        await conn.execute(
            """
            INSERT INTO meeting_notes (
                meeting_id,
                project_id,
                meeting_datetime,
                title,
                attendees,
                notes_text
            )
            VALUES ($1,$2,$3,$4,$5,$6)
            """,
            source_id,
            data["project_id"],
            data["timestamp"],
            "Imported Meeting",
            data["sender"],
            data["content"],
        )

    elif source_type == "chat":

        await conn.execute(
            """
            INSERT INTO chat_messages (
                chat_id,
                project_id,
                sender_id,
                channel,
                message_type,
                message,
                timestamp
            )
            VALUES ($1,$2,$3,$4,$5,$6,$7)
            """,
            source_id,
            data["project_id"],
            data["sender"],
            "agent-chat",
            "text",
            data["content"],
            data["timestamp"],
        )

    else:
        raise ValueError(f"Unsupported source type: {source_type}")

    return source_id


# =========================================================
# CHUNKING
# =========================================================

def _chunk_text(content: str, source_type: str) -> list[str]:
    return chunker.chunk_text(content, mode=source_type)


# =========================================================
# EXTRACTION
# =========================================================

async def _extract_from_chunk(
    chunk: str,
    source_id: str,
    source_type: str,
    project_id: str,
    conn,
):

    matched_tasks = await vector_service.search_tasks(chunk, project_id)

    result = llm_service.extract_changes(chunk, matched_tasks, source_type)

    changes = result.get("changes", []) if isinstance(result, dict) else []

    return [ExtractedChange(**c) for c in changes]


# =========================================================
# CONFIDENCE
# =========================================================

def _calculate_confidence(change: ExtractedChange, source_type: str):
    return confidence.compute_confidence(change, source_type)


# =========================================================
# ROUTING
# =========================================================

async def _route_extraction(
    change: ExtractedChange,
    source_id: str,
    source_type: str,
    score: float,
    deductions: list[str],
    conn,
) -> str:

    if score >= 0.5:

        await approval_service.create_draft(
            conn,
            change=change,
            source_id=source_id,
            source_type=source_type,
            confidence=score,
            deductions=deductions,
        )

        return "queued"

    else:

        await _create_clarification(change, source_id, conn)

        return "held"


# =========================================================
# CLARIFICATIONS
# =========================================================

async def _create_clarification(change: ExtractedChange, source_id: str, conn) -> str:

    row = await conn.fetchrow(
        """
        INSERT INTO clarifications (
            task_id,
            title,
            question,
            created_at,
            source_id
        )
        VALUES ($1,$2,$3,$4,$5)
        RETURNING id
        """,
        change.task_id,
        f"Missing or ambiguous {change.change_type} value",
        f"Please confirm: proposed value {change.proposed_value}",
        datetime.utcnow(),
        source_id,
    )

    return str(row["id"])


# =========================================================
# INDEXING (NON-BLOCKING)
# =========================================================

def _index_source(source_id: str, source_type: str, content: str, project_id: str) -> None:
    try:
        vector_service.index_source(source_id, source_type, content, project_id)
    except Exception:
        pass


# =========================================================
# REPROCESS CLARIFICATION
# =========================================================

async def reprocess_after_clarification(
    clarification_id: str,
    pm_answer: str,
    conn,
):

    clarification = await conn.fetchrow(
        """
        SELECT source_id
        FROM clarifications
        WHERE id = $1
        """,
        clarification_id,
    )

    if not clarification:
        raise ValueError("Clarification not found")

    source_id = clarification["source_id"]

    source_row = await conn.fetchrow(
        """
        SELECT content, project_id
        FROM emails
        WHERE id = $1

        UNION ALL

        SELECT notes_text AS content, project_id
        FROM meeting_notes
        WHERE id = $1

        UNION ALL

        SELECT message AS content, project_id
        FROM chat_messages
        WHERE id = $1
        """,
        source_id,
    )

    if not source_row:
        raise ValueError("Source not found")

    clarified_content = (
        f"{source_row['content']}\n\n[PM Clarification]: {pm_answer}"
    )

    return await process_source(
        source_type="clarified",
        project_id=source_row["project_id"],
        content=clarified_content,
        sender="system",
        timestamp=datetime.utcnow(),
        conn=conn,
    )