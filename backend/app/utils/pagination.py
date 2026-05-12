from __future__ import annotations
from typing import Any, List, Dict, Tuple
from sqlalchemy.orm import Query

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
DEFAULT_OFFSET = 0


class PageParams:
    def __init__(self, limit: int = DEFAULT_PAGE_SIZE, offset: int = DEFAULT_OFFSET):
        self.limit = max(1, min(limit or DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE))
        self.offset = max(0, offset or DEFAULT_OFFSET)

    def to_dict(self) -> dict:
        return {"limit": self.limit, "offset": self.offset}


class PaginatedResponse(dict):
    def __init__(self, items: List[Any], total: int, params: PageParams):
        super().__init__(
            {
                "items": items,
                "meta": {
                    "total": total,
                    "limit": params.limit,
                    "offset": params.offset,
                    "has_more": (params.offset + params.limit) < total,
                },
            }
        )


def get_page_params(limit: int | None = None, offset: int | None = None) -> PageParams:
    """Validates limit and offset, applies defaults, and clamps limit to MAX_PAGE_SIZE."""
    return PageParams(limit=limit or DEFAULT_PAGE_SIZE, offset=offset or DEFAULT_OFFSET)


def paginate_query(query: Query, params: PageParams) -> Tuple[List[Any], int]:
    """Applies pagination to a SQLAlchemy query and returns items and total count."""
    total = query.count()
    items = query.limit(params.limit).offset(params.offset).all()
    return items, total


def format_paginated_response(items: List[Any], total: int, params: PageParams) -> Dict[str, Any]:
    """Wraps paginated results into a consistent JSON structure."""
    has_more = (params.offset + params.limit) < total
    return {
        "items": items,
        "meta": {
            "total": total,
            "limit": params.limit,
            "offset": params.offset,
            "has_more": has_more,
        },
    }


def calculate_total_pages(total: int, limit: int) -> int:
    """Calculates total pages based on total records and page size."""
    if limit <= 0:
        return 1
    pages = (total + limit - 1) // limit
    return max(pages, 1)