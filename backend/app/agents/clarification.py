from agent_framework import Agent, tool
from app.services import vector_service, db_service, search_service
from app.schemas.extraction import ExtractedChange
from app.utils import prompts
from datetime import datetime
from sqlalchemy import text

class ClarificationAgent(Agent):
    def __init__(self):
        super().__init__(client=None, name="clarification", description="Generates clarification questions and handles PM answers")
        
    @tool(name="search_people_candidates")
    def search_people_candidates(self, name_mention: str):
        return search_service.search_people(name_mention)

    @tool(name="get_source_snippet")
    def get_source_snippet(self, source_id: str, source_type: str):
        table_map = {"email": "emails", "meeting": "meeting_notes", "chat": "chat_messages"}
        table = table_map.get(source_type, "emails")
        result = db_service.fetch_from_db("get_source_snippet", f"SELECT content FROM {table} WHERE id=:id", source_id)
        return result.get("content", result) if isinstance(result, dict) else result

    @tool(name="save_clarification_request")
    def save_clarification_request(self, task_id: str, question: str, source_id: str, urgency: str = "Medium"):
        db_service.fetch_from_db(
            "save_clarification_request",
            """INSERT INTO clarifications (task_id, question, source_id, urgency, created_at, resolved)
            VALUES (:task_id, :question, :source_id, :urgency, :created_at, FALSE) RETURNING id""",
            {
                "task_id": task_id,
                "question": question,
                "source_id": source_id,
                "urgency": urgency,
                "created_at": datetime.utcnow(),
            },
        )

    @tool(name="process_answer")
    def process_answer(self, clarification_id: str, pm_answer: str, session) -> ExtractedChange:
        # FIX: raw string SQL is rejected by SQLAlchemy 2.x; both statements must use text().
        session.execute(
            text(
                "UPDATE clarifications SET resolved=TRUE, resolved_at=:ts, pm_answer=:ans WHERE id=:id"
            ),
            {"ts": datetime.utcnow(), "ans": pm_answer, "id": clarification_id},
        )
        session.commit()
        row = session.execute(
            text("SELECT task_id, question, source_id FROM clarifications WHERE id=:id"),
            {"id": clarification_id},
        ).fetchone()
        return ExtractedChange(
            task_id=row.task_id,
            task_title_mentioned=row.question,
            change_type="clarified",
            proposed_value=pm_answer,
            evidence=f"PM clarification: {pm_answer}",
        )