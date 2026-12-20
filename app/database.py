from motor.motor_asyncio import AsyncIOMotorClient
from app.config import get_settings


class MongoDatabase:
    client: AsyncIOMotorClient | None = None


mongo = MongoDatabase()


async def connect_db() -> None:
    settings = get_settings()
    mongo.client = AsyncIOMotorClient(
        settings.mongodb_uri,
        serverSelectionTimeoutMS=1000,
        connectTimeoutMS=1000,
    )
    await mongo.client.admin.command("ping")


async def close_db() -> None:
    if mongo.client:
        mongo.client.close()


def get_collection(name: str):
    settings = get_settings()
    if mongo.client is None:
        raise RuntimeError("MongoDB is not connected")
    return mongo.client[settings.mongodb_db][name]
