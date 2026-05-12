import asyncpg
from typing import Optional, Any

from app.config import get_settings

settings = get_settings()


# =========================================================
# GLOBAL POOL
# =========================================================

pool: Optional[asyncpg.Pool] = None


# =========================================================
# LIFECYCLE
# =========================================================


async def open_db():
    """Initialize asyncpg connection pool."""

    global pool

    if pool is None:
        pool = await asyncpg.create_pool(
            dsn=settings.DATABASE_URL,
            min_size=1,
            max_size=20,
            command_timeout=30,
        )

    print("✓ PostgreSQL asyncpg pool opened")


async def close_connections():
    """Close asyncpg pool safely."""

    global pool

    if pool is not None:
        await pool.close()
        pool = None
        print("✓ PostgreSQL asyncpg pool closed")


# =========================================================
# INTERNAL
# =========================================================

def _get_pool() -> asyncpg.Pool:
    if pool is None:
        raise RuntimeError("Database not initialized. Call open_db() first.")
    return pool


# =========================================================
# QUERY HELPERS
# =========================================================

async def fetch_all(query: str, *params):
    """Return list of records (dict-like)."""

    async with _get_pool().acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]


async def fetch_one(query: str, *params):
    """Return single row as dict."""

    async with _get_pool().acquire() as conn:
        row = await conn.fetchrow(query, *params)
        return dict(row) if row else None


async def fetch_val(query: str, *params):
    """Return single scalar value."""

    async with _get_pool().acquire() as conn:
        return await conn.fetchval(query, *params)


async def execute(query: str, *params):
    """Execute INSERT/UPDATE/DELETE."""

    async with _get_pool().acquire() as conn:
        await conn.execute(query, *params)
        return True
    
async def execute_many(query: str, params_list: list):
    """
    Batch insert/update for better performance.
    """

    async with _get_pool().acquire() as conn:
        await conn.executemany(query, params_list)
        return True


async def execute_returning(query: str, *params):
    """Execute query and return row."""

    async with _get_pool().acquire() as conn:
        row = await conn.fetchrow(query, *params)
        return dict(row) if row else None


# =========================================================
# TRANSACTION HELPER
# =========================================================

from contextlib import asynccontextmanager


@asynccontextmanager
async def transaction():
    """
    Safe transaction wrapper for multi-step operations.
    Usage:
        async with transaction() as conn:
            await conn.execute(...)
    """

    async with _get_pool().acquire() as conn:
        async with conn.transaction():
            yield conn