from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING
from app.core.config import settings

client: AsyncIOMotorClient | None = None
db: AsyncIOMotorDatabase | None = None


async def connect_to_mongo() -> None:
    global client, db
    client = AsyncIOMotorClient(
        settings.mongo_url,
        serverSelectionTimeoutMS=10000,
        connectTimeoutMS=10000,
        tz_aware=True,
    )
    await client.admin.command("ping")
    db = client[settings.database_name]
    await create_indexes()


async def create_indexes() -> None:
    assert db is not None
    await db.users.create_index([("email", ASCENDING)], unique=True)
    await db.jobs.create_index([("job_code", ASCENDING)], unique=True)
    await db.jobs.create_index([("status", ASCENDING), ("created_at", DESCENDING)])
    await db.jobs.create_index([("title", ASCENDING)])
    await db.audit_logs.create_index([("created_at", DESCENDING)])


async def close_mongo_connection() -> None:
    global client, db
    if client is not None:
        client.close()
    client = None
    db = None


def get_database() -> AsyncIOMotorDatabase:
    if db is None:
        raise RuntimeError("MongoDB is not connected")
    return db
