from agent_framework import Agent, tool
from app.services import db_service, vector_service, llm_service
from app.utils import graph, prompts
from app.schemas.common import WorkloadLevel
from app.schemas.dashboard import TopRiskItem
from app.schemas.task import SituationBadge

class PriorityRiskAgent(Agent):
    def __init__(self):
        super().__init__(client=None, name="priority_risk", description="Computes task urgency and risk reasoning via GPT")

    @tool(name="get_task_details")
    def get_task_details(self, task_id: str):
        return db_service.fetch_from_db("get_task_details", f"SELECT * FROM tasks WHERE id=:id", task_id)

    @tool(name="search_risk_signals")
    def search_risk_signals(self, task_title: str, project_id: str):
        matches = vector_service.search_comms(query=task_title, project_id=project_id)
        return [m.get("content", "") for m in matches]

    @tool(name="count_downstream_tasks")
    def count_downstream_tasks(self, task_id: str):
        downstream = graph.get_downstream_tasks(db_service.get_session(), task_id)
        return len(downstream)

    @tool(name="compute_urgency_score")
    def compute_urgency_score(self, task_json: dict, overdue_days: int, downstream_count: int, comms_signals: list[str]):
        has_signals = 5 if comms_signals else 0
        base = 20 if overdue_days > 0 else 0
        score = base + (downstream_count * 2) + has_signals
        return float(min(score, 100))

    @tool(name="generate_why_text")
    def generate_why_text(self, task_json: dict, urgency_score: float, comms_signals_json: list[str]):
        return llm_service.generate_risk_reason(task=task_json, urgency_score=urgency_score, comms_signals=comms_signals_json)
