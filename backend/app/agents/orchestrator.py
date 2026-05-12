from agent_framework import Agent, tool

from app.agents.extraction import ExtractionAgent
from app.agents.clarification import ClarificationAgent
from app.services import approval_service


class OrchestratorAgent(Agent):
    def __init__(self):
        super().__init__(
            client=None,
            name="orchestrator",
            description="Coordinates pipeline (LLM extraction → matching → confidence → approval)"
        )

        self.extraction = ExtractionAgent()
        self.clarification = ClarificationAgent()

    # =========================================================
    # PIPELINE
    # =========================================================
    @tool(name="run_pipeline")
    async def run_pipeline(self, payload: dict):

        message = payload.get("message", "")
        source_type = payload.get("type", "email")
        project_id = payload.get("project_id")

        # =====================================================
        # 1. LLM EXTRACTION (FIXED)
        # =====================================================
        extracted = await self.extraction.llm_extract(
            content=message,
            source_type=source_type
        )

        # =====================================================
        # 2. VECTOR MATCH
        # =====================================================
        similar_tasks = await self.extraction.search_similar_tasks(
            query=extracted.get("title") or message,
            project_id=project_id,
            top_k=5
        )

        extracted["similar_tasks"] = similar_tasks

        extraction_result = extracted

        # =====================================================
        # 3. CONFIDENCE
        # =====================================================
        confidence_result = await self.extraction.compute_confidence(
            extracted_change=extraction_result,
            source_type=source_type
        )

        confidence_score = confidence_result.get("score", 0.0)
        deductions = confidence_result.get("deductions", [])

        result = {
            "extraction": extraction_result,
            "confidence": confidence_score,
            "deductions": deductions
        }

        # =====================================================
        # 4. APPROVAL FLOW
        # =====================================================
        if confidence_score > 0.75:

            await approval_service.create_draft(
                change={
                    "task_id": payload.get("task_id", "unknown"),
                    "change_type": "auto_extracted",
                    "evidence": extraction_result,
                },
                source_id=payload.get("source_id"),
                source_type=source_type,
                confidence=confidence_score,
                deductions=deductions
            )

        elif confidence_score < 0.5:

            await self.clarification.search_people_candidates(message)

        return {
            "state": "done",
            "result": result
        }

    # =========================================================
    # FRONTEND ENTRYPOINT
    # =========================================================
    @tool(name="handle_query")
    async def handle_query(self, session_id: str, project_id: str, message: str):

        payload = {
            "message": message,
            "project_id": project_id,
            "session_id": session_id,
            "type": "email"
        }

        response = await self.run_pipeline(payload)

        result = response.get("result", {})

        return {
            "confidence": result.get("confidence", 0),
            "extraction": result.get("extraction", {}),
            "deductions": result.get("deductions", [])
        }


orchestrator_agent = OrchestratorAgent()