"""
Search Service — Read-only async search operations against Azure Cognitive Search.
Uses httpx for non-blocking HTTP calls (FastAPI-safe).
"""

from typing import List, Dict, Optional
import httpx

from app.services import db_service, llm_service

from app.config import get_settings

settings = get_settings()

_headers = {
    "Content-Type": "application/json",
    "api-key": settings.AZURE_SEARCH_API_KEY,
}

# =========================================================
# INTERNAL HELPERS
# =========================================================

def _search_url(index_name: str) -> str:
    return (
        f"{settings.AZURE_SEARCH_ENDPOINT}"
        f"/indexes/{index_name}/docs/search"
        f"?api-version=2023-10-01-Preview"
    )


async def _post(payload: dict, index_name: str) -> dict:
    """Shared async HTTP caller for Azure Search."""

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                _search_url(index_name),
                headers=_headers,
                json=payload,
            )

        # Azure Search returns useful error body sometimes
        if response.status_code != 200:
            try:
                return response.json()
            except Exception:
                return {}

        return response.json()

    except httpx.RequestError:
        return {}


# =========================================================
# SEARCH TASKS
# =========================================================

async def search_tasks(chunk, project_id=None, top_k=5):

    vector = await llm_service.embed(chunk)

    payload = {
        "vectorQueries": [
            {
                "kind": "vector",
                "vector": vector,
                "fields": "contentVector",
                "k": top_k
            }
        ],
        "top": top_k
    }

    if project_id:
        payload["filter"] = f"project_id eq '{project_id}'"

    result = await _post(payload, "task_index")
    return result.get("value", [])

# =========================================================
# SEARCH PEOPLE
# =========================================================

async def search_people(
    name_mention: str,
    top_k: int = 3,
) -> List[Dict]:

    payload = {
        "search": name_mention,
        "top": top_k,
        "queryType": "semantic",
    }

    result = await _post(payload, "people_index")
    return result.get("value", [])


# =========================================================
# SEARCH COMMUNICATIONS
# =========================================================

async def search_comms(
    query: str,
    project_id: Optional[str] = None,
    source_type: Optional[str] = None,
    top_k: int = 10,
) -> List[Dict]:

    filters = []

    if project_id:
        filters.append(f"project_id eq '{project_id}'")

    if source_type:
        filters.append(f"source_type eq '{source_type}'")

    payload = {
        "search": query,
        "top": top_k,
        "queryType": "semantic",
        "semanticConfiguration": "semantic-config",
    }

    if filters:
        payload["filter"] = " and ".join(filters)

    result = await _post(payload, "comms_index")
    return result.get("value", [])