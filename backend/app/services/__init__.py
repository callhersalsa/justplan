from .db_service import pool, open_db, close_connections
from .blob_service import upload_file, download_as_text, get_sas_url
from .search_service import search_tasks, search_people, search_comms
from .vector_service import (
    index_tasks,
    index_source,
    delete_from_index,
    ensure_indexes_exist,
    warm_up,
)
from .llm_service import (
    initialize_client,
    extract_changes,
    generate_clarification_question,
    generate_change_justification,
    generate_risk_reason,
    answer_query,
    generate_project_insight,
)
from .ingestion_service import process_source, reprocess_after_clarification
from .approval_service import (
    get_all as get_approvals,
    get_by_id as get_approval,
    approve,
    reject,
    simulate_impact,
    get_sources,
    count_pending,
    create_draft,
)
from .task_service import (
    get_all as get_tasks,
    get_by_id as get_task,
    apply_approved_change,
    compute_health_score,
    get_dashboard_metrics,
    compute_workload,
)
from .project_service import (
    get_all as get_projects,
    get_by_id as get_project,
    create,
    update_project_status,
    get_change_log,
    get_project_ai_insight,
)
from .people_service import (
    get_people,
    get_users,
    get_by_person_id,
    create_person,
    update_person_stats,
)

__all__ = [
    # DB & core utils
    "open_db",
    "close_connections",
    "upload_file",
    "download_as_text",
    "get_sas_url",
    "search_tasks",
    "search_people",
    "search_comms",
    "index_tasks",
    "index_source",
    "delete_from_index",
    "ensure_indexes_exist",
    "warm_up",
    "initialize_client",
    "extract_changes",
    "generate_clarification_question",
    "generate_change_justification",
    "generate_risk_reason",
    "answer_query",
    "generate_project_insight",
    "process_source",
    "reprocess_after_clarification",
    # approval
    "get_approvals",
    "get_approval",
    "approve",
    "reject",
    "simulate_impact",
    "get_sources",
    "count_pending",
    "create_draft",
    # tasks
    "get_tasks",
    "get_task",
    "apply_approved_change",
    "compute_health_score",
    "get_dashboard_metrics",
    "compute_workload",
    # projects
    "get_projects",
    "get_project",
    "create",
    "update_project_status",
    "get_change_log",
    "get_project_ai_insight",
    # people
    "get_people",
    "get_users",
    "get_by_person_id",
    "create_person",
    "update_person_stats",
]