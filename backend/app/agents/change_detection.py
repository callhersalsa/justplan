from agent_framework import Agent, tool
from app.services import db_service, llm_service
from app.schemas.snapshot import SnapshotFieldDiff, SnapshotComparisonOut
from app.utils import prompts
from datetime import datetime
from sqlalchemy import text

class ChangeDetectionAgent(Agent):
    def __init__(self):
        super().__init__(client=None, name="change_detection", description="Detect differences between baseline and current snapshots")

    @tool(name="get_baseline_snapshot")
    def get_baseline_snapshot(self, task_id: str):
        return db_service.fetch_from_db("get_baseline_snapshot", "SELECT * FROM snapshots WHERE task_id=:id AND snapshot_type='baseline'", task_id)

    @tool(name="get_current_snapshot")
    def get_current_snapshot(self, task_id: str):
        return db_service.fetch_from_db("get_current_snapshot", "SELECT * FROM snapshots WHERE task_id=:id AND snapshot_type='current'", task_id)

    @tool(name="diff_fields")
    def diff_fields(self, baseline: dict, proposed_changes: dict):
        diffs = []
        for key, new_val in proposed_changes.items():
            old_val = baseline.get(key)
            if old_val != new_val:
                diffs.append({"field_name": key, "baseline_value": str(old_val), "current_value": str(new_val)})
        return diffs

    @tool(name="generate_justification")
    def generate_justification(self, task_id: str, diffs_json: list[dict], evidence: str):
        return llm_service.generate_change_justification(task_id, diffs_json, evidence)

    @tool(name="get_snapshot_diff")
    def get_snapshot_diff(self, task_id: str, session) -> SnapshotComparisonOut:
        base_row = session.execute(text("SELECT * FROM snapshots WHERE task_id=:id AND snapshot_type='baseline'"), {"id": task_id}).fetchone()
        curr_row = session.execute(text("SELECT * FROM snapshots WHERE task_id=:id AND snapshot_type='current'"), {"id": task_id}).fetchone()
        baseline = dict(base_row or {})
        current = dict(curr_row or {})
        diffs = [SnapshotFieldDiff(field_name=k, baseline_value=str(baseline.get(k, "")), current_value=str(v)) for k, v in current.items() if baseline.get(k) != v]
        return SnapshotComparisonOut(task_id=task_id, task_title="", project_id=baseline.get("project_id"), has_changes=len(diffs) > 0, diffs=diffs, snapshot_type="current", comparison_generated_at=datetime.utcnow().date())
