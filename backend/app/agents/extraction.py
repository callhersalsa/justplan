from agent_framework import Agent, tool
from app.services import search_service, db_service, llm_service
from app.utils import confidence
import json


class ExtractionAgent(Agent):
    def __init__(self):
        super().__init__(
            client=None,
            name="extraction",
            description="Extract raw text into structured changes"
        )

    # =====================================================
    # LLM EXTRACTION (INI YANG HARUS DIPAKE)
    # =====================================================
    @tool(name="llm_extract")
    async def llm_extract(self, content: str, source_type: str):

        prompt = f"""
    Extract structured task info.

    Return STRICT JSON ONLY:

    {{
    "owner": string | null,
    "title": string | null,
    "description": string | null,
    "proposed_date": string | null,
    "assignee": string | null,
    "contradicts_plan": boolean,
    "confidence_hints": {{
        "owner_mentioned": boolean,
        "date_explicit": boolean
    }}
    }}

    INPUT:
    {content}
    """

        raw = llm_service.complete(
            system_prompt="You are a strict JSON extraction engine. Output ONLY valid JSON.",
            user_prompt=prompt,
            json_mode=True
        )

        return json.loads(raw)
    # =====================================================
    # SEARCH
    # =====================================================
    @tool(name="search_similar_tasks")
    async def search_similar_tasks(self, query: str, project_id: str, top_k: int = 5):
        return await search_service.search_tasks(
            query,
            project_id=project_id,
            top_k=top_k
        )

    # =====================================================
    # CONFIDENCE ENGINE
    # =====================================================
    @tool(name="compute_confidence")
    async def compute_confidence(self, extracted_change: dict, source_type: str):

        owner_mentioned = bool(extracted_change.get("owner") or extracted_change.get("assignee"))

        date_explicit = bool(extracted_change.get("proposed_date"))

        task_match_found = bool(extracted_change.get("similar_tasks"))

        contradicts_plan = bool(extracted_change.get("contradicts_plan", False))

        proposed_date = extracted_change.get("proposed_date")

        is_chat = source_type == "chat"
        is_email = source_type == "email"
        is_meeting = source_type == "meeting"

        score, deductions = confidence.calculate_confidence(
            owner_mentioned=owner_mentioned,
            date_explicit=date_explicit,
            is_chat=is_chat,
            is_email=is_email,
            is_meeting=is_meeting,
            contradicts_plan=contradicts_plan,
            task_match_found=task_match_found,
            proposed_date=proposed_date,
        )

        return {
            "score": score,
            "deductions": deductions
        }

    # =====================================================
    # DB ACCESS
    # =====================================================
    @tool(name="get_task_by_id")
    async def get_task_by_id(self, task_id: str):
        return await db_service.fetch_from_db(
            "get_task_by_id",
            "SELECT * FROM tasks WHERE id=:id",
            {"id": task_id},
        )
