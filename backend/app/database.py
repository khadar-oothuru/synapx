"""
MongoDB database connection and utilities.
Uses Motor for async MongoDB operations.
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import get_settings

settings = get_settings()

# Global database client
_client: AsyncIOMotorClient | None = None
_database: AsyncIOMotorDatabase | None = None


async def connect_to_mongodb():
    """Connect to MongoDB on application startup."""
    global _client, _database
    _client = AsyncIOMotorClient(settings.mongodb_url)
    _database = _client[settings.mongodb_db_name]
    
    # Create indexes
    await _database.claims.create_index("claim_id", unique=True)
    await _database.claims.create_index("policy_number")
    await _database.claims.create_index("created_at")
    
    print(f"Connected to MongoDB: {settings.mongodb_db_name}")


async def close_mongodb_connection():
    """Close MongoDB connection on application shutdown."""
    global _client
    if _client:
        _client.close()
        print("Closed MongoDB connection")


def get_database() -> AsyncIOMotorDatabase:
    """Get the database instance."""
    if _database is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongodb first.")
    return _database


def get_claims_collection():
    """Get the claims collection."""
    return get_database().claims
