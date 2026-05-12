# Service Smoke Test Suite (Async-Compatible)
# ==========================================
# This file tests ALL services using db_service (NO app.db module)
# Compatible with asyncpg-style db_service + mixed sync service layer

import asyncio

from app.services import (
    task_service,
    approval_service,
    vector_service,
    search_service,
    db_service,
)

# =========================================================
# CONFIG
# =========================================================

TEST_PROJECT_ID = "TEST-PROJECT"
TEST_PERSON_ID = "TEST-PERSON"

# =========================================================
# DB HEALTH CHECK
# =========================================================

async def test_db_connection():
    print("\n[DB] Checking connection...")
    try:
        val = await db_service.fetch_val("SELECT 1")
        print("[DB] OK ->", val)
    except Exception as e:
        print("[DB] FAILED ->", e)


# =========================================================
# TASK SERVICE TESTS (SYNC SERVICE)
# =========================================================

async def test_task_service():
    print("\n[TASK] Testing task service...")

    try:
        tasks = task_service.get_all(
            session=db_service,
            project_id=TEST_PROJECT_ID,
        )
        print("[TASK] get_all ->", len(tasks))

        metrics = task_service.get_dashboard_metrics(session=db_service)
        print("[TASK] metrics ->", metrics)

        health = task_service.compute_health_score(
            TEST_PROJECT_ID,
            db_service,
        )
        print("[TASK] health score ->", health)

    except Exception as e:
        print("[TASK] FAILED ->", e)


# =========================================================
# APPROVAL SERVICE TESTS (SYNC SERVICE)
# =========================================================

async def test_approval_service():
    print("\n[APPROVAL] Testing approval service...")

    try:
        pending = approval_service.count_pending(db_service)
        print("[APPROVAL] pending ->", pending)

        recent = approval_service.get_recent(db_service)
        print("[APPROVAL] recent ->", len(recent))

    except Exception as e:
        print("[APPROVAL] FAILED ->", e)


# =========================================================
# SEARCH SERVICE TESTS (ASYNC)
# =========================================================

async def test_search_service():
    print("\n[SEARCH] Testing search service...")

    try:
        tasks = await search_service.search_tasks(
            "test",
            project_id=TEST_PROJECT_ID,
        )
        print("[SEARCH] tasks ->", len(tasks))

        people = await search_service.search_people("john")
        print("[SEARCH] people ->", len(people))

        comms = await search_service.search_comms(
            "risk",
            project_id=TEST_PROJECT_ID,
        )
        print("[SEARCH] comms ->", len(comms))

    except Exception as e:
        print("[SEARCH] FAILED ->", e)


# =========================================================
# VECTOR SERVICE TESTS
# =========================================================

async def test_vector_service():
    print("\n[VECTOR] Testing vector service...")

    try:
        vector_service.ensure_indexes_exist()
        print("[VECTOR] indexes ensured")

        await vector_service.warm_up()
        print("[VECTOR] warmup done")

    except Exception as e:
        print("[VECTOR] FAILED ->", e)


# =========================================================
# DB RAW TEST
# =========================================================

async def test_raw_db():
    print("\n[DB] Raw query test...")

    try:
        val = await db_service.fetch_val("SELECT NOW()")
        print("[DB] time ->", val)
    except Exception as e:
        print("[DB] FAILED ->", e)


# =========================================================
# FULL RUN
# =========================================================

async def run_all_tests():
    print("==============================")
    print("SERVICE SMOKE TEST START")
    print("==============================")

    await test_db_connection()
    await test_raw_db()
    await test_task_service()
    await test_approval_service()
    await test_search_service()
    await test_vector_service()

    print("\n==============================")
    print("TEST COMPLETE")
    print("==============================")


# =========================================================
# ENTRYPOINT
# =========================================================

if __name__ == "__main__":
    asyncio.run(run_all_tests())