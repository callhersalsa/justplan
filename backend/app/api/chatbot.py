from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.services import db_service, ingestion_service
from app.agents import orchestrator, clarification
from app.schemas.chatbot import (
    ChatbotMessageIn,
    ChatbotMessageOut,
    ChatbotSessionOut,
    ClarificationListItem,
    ClarificationDetailOut,
    ClarificationAnswerIn,
    ClarificationResultOut,
)

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


# =========================================================
# CHAT
# =========================================================

@router.post("/chat", response_model=ChatbotMessageOut)
async def send_chat_message(data: ChatbotMessageIn):
    try:
        is_meeting_notes = bool(
            (data.project_id and ("\n" in data.message)) or len(data.message) > 500
        )

        chatbot_session_id = data.session_id
        if not chatbot_session_id:
            chatbot_session_id = await db_service.execute_returning(
                """
                INSERT INTO chat_sessions (context, created_at)
                VALUES ($1, $2)
                RETURNING id
                """,
                {"current_focus": None, "detected_mentions": [], "recent_extractions": []},
                datetime.utcnow(),
            )
            chatbot_session_id = chatbot_session_id["id"]

        if is_meeting_notes:
            result = await ingestion_service.process_source(
                source_type="meeting",
                project_id=data.project_id,
                content=data.message,
                sender="PM",
                timestamp=datetime.utcnow(),
            )

            return ChatbotMessageOut(
                session_id=chatbot_session_id,
                content="Meeting notes ingested successfully.",
                role="assistant",
                created_at=datetime.utcnow(),
            )

        answer = await orchestrator.orchestrator_agent.handle_query(
            session_id=chatbot_session_id,  # Tambahkan baris ini!
            project_id=data.project_id,
            message=data.message,
        )
        
        final_answer = answer if isinstance(answer, str) else str(answer)
        
        return ChatbotMessageOut(
            session_id=chatbot_session_id,
            content=answer,
            role="assistant",
            created_at=datetime.utcnow(),
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================================================
# SESSIONS
# =========================================================

@router.get("/chat/session/{session_id}", response_model=ChatbotSessionOut)
async def get_chat_session(session_id: str):
    sess = await db_service.fetch_one(
        "SELECT * FROM chat_sessions WHERE id = $1",
        session_id,
    )
    if not sess:
        raise HTTPException(status_code=404, detail="Chat session not found")

    return ChatbotSessionOut(**sess)


@router.delete("/chat/session/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_session(session_id: str):
    await db_service.execute(
        "DELETE FROM chat_sessions WHERE id = $1",
        session_id,
    )


# =========================================================
# CLARIFICATIONS
# =========================================================

@router.get("/clarifications", response_model=List[ClarificationListItem])
async def list_pending_clarifications(
    urgency: Optional[str] = None,
    project_id: Optional[str] = None,
):
    try:
        filters = []
        params = []

        if urgency:
            filters.append("urgency = $" + str(len(params) + 1))
            params.append(urgency)

        if project_id:
            filters.append("project_id = $" + str(len(params) + 1))
            params.append(project_id)

        query = "SELECT * FROM clarifications"
        if filters:
            query += " WHERE " + " AND ".join(filters)

        rows = await db_service.fetch_all(query, *params)
        return rows

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/clarifications/{clarification_id}", response_model=ClarificationDetailOut)
async def get_clarification_detail(clarification_id: str):
    try:
        result = await db_service.fetch_one(
            "SELECT * FROM clarifications WHERE id = $1",
            clarification_id,
        )

        if not result:
            raise HTTPException(status_code=404, detail="Clarification not found")

        return ClarificationDetailOut(**result)

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/clarifications/{clarification_id}/answer", response_model=ClarificationResultOut)
async def answer_clarification(
    clarification_id: str,
    data: ClarificationAnswerIn,
):
    try:
        clarification_result = await orchestrator.orchestrator_agent.process_answer(
            clarification_id,
            data.answer,
        )

        reprocess_result = await ingestion_service.reprocess_after_clarification(
            clarification_id,
            data.answer,
        )

        return ClarificationResultOut(
            clarification_id=clarification_id,
            resolved=clarification_result.resolved,
            items_queued=reprocess_result.items_queued,
            message="Clarification processed successfully.",
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))