from app.agents.orchestrator import orchestrator_agent

async def test():
    result = await orchestrator_agent.run_pipeline({
        "message": "Yuna Chong,wEATHER EXTREME, onsite consultation and reserach Bridge Expansion BUILDING SHOULDE BE EXTENDED to 100 meters and deadline must be extended,2024-12-01",
        "type": "email",   # or chat / meeting
        "project_id": "PRJ018"
    })
    print(result)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test())