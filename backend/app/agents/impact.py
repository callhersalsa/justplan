from agent_framework import Agent, tool
from app.services import db_service, task_service
from app.utils import graph, prompts
from app.schemas.approval import ImpactSummary
from datetime import datetime

class ImpactAgent(Agent):
    def __init__(self):
        super().__init__(client=None, name="impact", description="Simulates downstream impact of task changes using dependency graphs")

    @tool(name="load_dependency_graph")
    def load_dependency_graph(self, project_ids: list[str]):
        q = "SELECT predecessor_task_id, successor_task_id FROM dependencies WHERE project_id IN :pids"
        rows = db_service.fetch_from_db("load_dependency_graph", q, {"pids": tuple(project_ids)})
        graph_adj = {}
        for r in rows:
            src, tgt = r["predecessor_task_id"], r["successor_task_id"]
            graph_adj.setdefault(src, []).append(tgt)
        return graph_adj

    @tool(name="bfs_downstream")
    def bfs_downstream(self, task_id: str, graph_json: dict):
        return graph.bfs_downstream(task_id, graph_json)

    @tool(name="estimate_cascade_delay")
    def estimate_cascade_delay(self, affected_task_ids: list[str], proposed_change_json: dict):
        q = "SELECT dependency_type FROM dependencies WHERE successor_task_id IN :ids"
        rows = db_service.fetch_from_db("estimate_cascade_delay", q, {"ids": tuple(affected_task_ids)})
        base_delay = 2
        total = sum(base_delay * (1.5 if r["dependency_type"] == "FS" else 1.0) for r in rows)
        return int(total)

    @tool(name="check_critical_path")
    def check_critical_path(self, affected_task_ids: list[str]):
        q = "SELECT id FROM tasks WHERE id IN :ids AND slack = 0"
        rows = db_service.fetch_from_db("check_critical_path", q, {"ids": tuple(affected_task_ids)})
        return len(rows) > 0

    @tool(name="get_task_workloads")
    def get_task_workloads(self, person_ids: list[str]):
        results = []
        for pid in person_ids:
            wl = task_service.compute_workload(pid, db_service.get_session())
            results.append({"person_id": pid, "workload": wl.name})
        return results
