"""
Vector Service — Indexing and vector operations for Azure Cognitive Search.
Manages three semantic search indexes: task_index, people_index, and comms_index.
Handles schema creation, index initialization, and indexing (write operations).
Does not perform searches (see search_service.py for read operations).
"""

import asyncio
import httpx
from typing import List, Dict

from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
    SemanticConfiguration,
    SemanticSearch,
)
from azure.core.credentials import AzureKeyCredential

from app.config import get_settings

settings = get_settings()

_headers = {
    "Content-Type": "application/json",
    "api-key": settings.AZURE_SEARCH_API_KEY,
}


# =========================================================
# INTERNAL HELPERS
# =========================================================

def _build_index_schema(index_name: str) -> SearchIndex:
    fields = [
        SearchField(name="id", type=SearchFieldDataType.String, key=True, sortable=True, filterable=True),
        SearchField(name="project_id", type=SearchFieldDataType.String, filterable=True),
        SearchField(name="task_id", type=SearchFieldDataType.String, filterable=True),
        SearchField(name="source_type", type=SearchFieldDataType.String, filterable=True),
        SearchField(name="metadata", type=SearchFieldDataType.String),
        SearchField(name="title", type=SearchFieldDataType.String, searchable=True),
        SearchField(name="content", type=SearchFieldDataType.String, searchable=True),
        SearchField(
            name="contentVector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=1536,
            vector_search_profile_name="default-vector-profile",
        ),
    ]

    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="default-algorithm")],
        profiles=[
            VectorSearchProfile(
                name="default-vector-profile",
                algorithm_configuration_name="default-algorithm",
            )
        ],
    )

    return SearchIndex(name=index_name, fields=fields, vector_search=vector_search)


def _build_semantic_config(config_name: str) -> SemanticConfiguration:
    return SemanticConfiguration(
        name=config_name,
        prioritized_fields={
            "title_field": {"field_name": "title"},
            "prioritized_content_fields": [{"field_name": "content"}],
        },
    )


def _index_url(index_name: str) -> str:
    return (
        f"{settings.AZURE_SEARCH_ENDPOINT}"
        f"/indexes/{index_name}/docs/index"
        f"?api-version=2023-10-01-Preview"
    )


# =========================================================
# INDEX INITIALIZATION
# =========================================================

def ensure_indexes_exist():
    endpoint = settings.AZURE_SEARCH_ENDPOINT
    key = settings.AZURE_SEARCH_API_KEY
    semantic_name = settings.AZURE_SEARCH_SEMANTIC_CONFIGURATION_NAME

    client = SearchIndexClient(endpoint=endpoint, credential=AzureKeyCredential(key))

    index_names = ["task_index", "people_index", "comms_index"]
    existing_indexes = [i.name for i in client.list_indexes()]

    for index_name in index_names:
        if index_name not in existing_indexes:
            client.create_index(_build_index_schema(index_name))

        index = client.get_index(index_name)
        semantic_search = index.semantic_search or SemanticSearch(configurations=[])
        existing = [c.name for c in semantic_search.configurations]

        if semantic_name not in existing:
            semantic_search.configurations.append(_build_semantic_config(semantic_name))
            index.semantic_search = semantic_search
            client.create_or_update_index(index)


# =========================================================
# WARMUP
# =========================================================

async def warm_up():
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.post(
                f"{settings.AZURE_SEARCH_ENDPOINT}/indexes/task_index/docs/search?api-version=2023-10-01-Preview",
                headers=_headers,
                json={"search": "*", "top": 1},
            )

        if r.status_code == 200:
            print("✓ Azure Search warmup successful.")
        else:
            print(f"⚠ warmup failed: {r.status_code}")

    except Exception as e:
        print(f"⚠ warmup error: {e}")


# =========================================================
# INDEXING CORE
# =========================================================

async def _post(payload: dict, index_name: str) -> dict:
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(
            _index_url(index_name),
            headers=_headers,
            json=payload,
        )

        if resp.status_code not in (200, 201):
            return {}

        return resp.json()


# =========================================================
# INDEX TASKS
# =========================================================

def index_tasks(tasks: List[Dict]) -> None:
    if not tasks:
        return

    payload = {
        "value": [
            {"@search.action": "mergeOrUpload", **t}
            for t in tasks
        ]
    }

    asyncio.create_task(_post_sync(payload, "task_index"))


def index_people(people: List[Dict]) -> None:
    if not people:
        return

    payload = {
        "value": [
            {"@search.action": "mergeOrUpload", **p}
            for p in people
        ]
    }

    asyncio.create_task(_post_sync(payload, "people_index"))


def index_source(source_id: str, source_type: str, content: str, project_id: str) -> None:
    doc = {
        "id": source_id,
        "source_type": source_type,
        "content": content,
        "project_id": project_id,
        "@search.action": "mergeOrUpload",
    }

    asyncio.create_task(_post_sync({"value": [doc]}, "comms_index"))


def delete_from_index(index_name: str, document_id: str) -> None:
    payload = {
        "value": [
            {"@search.action": "delete", "id": document_id}
        ]
    }

    asyncio.create_task(_post_sync(payload, index_name))


# =========================================================
# INTERNAL ASYNC WRAPPER (safe fire-and-forget)
# =========================================================

async def _post_sync(payload: dict, index_name: str):
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            await client.post(
                _index_url(index_name),
                headers=_headers,
                json=payload,
            )
    except Exception:
        pass