from sqlalchemy.ext.asyncio import create_async_engine
from app.models.base import Base
from app.config import get_settings

# Import ALL your models here
from app.models.task import Task
from app.models.approval import Approval
# Add other models as needed

settings = get_settings() 

async def init_tables():
    """
    Connects to Postgres and creates tables.
    Fixed to handle Azure's SSL requirements and asyncpg compatibility.
    """
    db_url = settings.DATABASE_URL
    
    # 1. Standardize the driver prefix
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql+asyncpg://", 1)
    elif "postgresql+asyncpg://" not in db_url:
        db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    # 2. Fix 'sslmode' error: asyncpg uses 'ssl' keyword, not 'sslmode'
    # We strip query params from the URL to prevent SQLAlchemy from passing 
    # incompatible arguments like 'sslmode' to the asyncpg driver.
    if "?" in db_url:
        db_url = db_url.split("?")[0]

    try:
        # 3. Create engine with explicit SSL for Azure
        # connect_args={'ssl': True} is the asyncpg way to say 'sslmode=require'
        engine = create_async_engine(
            db_url,
            connect_args={"ssl": True} 
        )
        
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        await engine.dispose()
        print("✓ Database tables initialized successfully (SSL enabled)")
    except Exception as e:
        print(f"❌ Failed to initialize tables: {e}")
        raise e