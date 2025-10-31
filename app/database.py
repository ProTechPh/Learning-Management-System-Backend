from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import settings
from typing import Optional

class Database:
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None

database = Database()


async def connect_to_mongo():
    """Connect to MongoDB"""
    try:
        database.client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=5000
        )
        database.db = database.client[settings.MONGODB_DB_NAME]
        
        # Test the connection
        await database.client.admin.command('ping')
        print(f"✓ Connected to MongoDB: {settings.MONGODB_DB_NAME}")
        
        # Create indexes
        await create_indexes()
    except Exception as e:
        print(f"✗ Failed to connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close MongoDB connection"""
    if database.client:
        database.client.close()
        print("Closed MongoDB connection")


async def create_indexes():
    """Create database indexes for better performance"""
    if database.db is None:
        return
    
    try:
        # User indexes
        await database.db.users.create_index("email", unique=True)
        
        # Course indexes
        await database.db.courses.create_index("instructor_id")
        await database.db.courses.create_index("status")
        
        # Enrollment indexes
        await database.db.enrollments.create_index([("user_id", 1), ("course_id", 1)], unique=True)
        await database.db.enrollments.create_index("user_id")
        await database.db.enrollments.create_index("course_id")
        
        # Lesson indexes
        await database.db.lessons.create_index("course_id")
        await database.db.lessons.create_index([("course_id", 1), ("order", 1)])
        
        # Assignment indexes
        await database.db.assignments.create_index("course_id")
        await database.db.assignments.create_index("due_date")
        
        # Quiz indexes
        await database.db.quizzes.create_index("course_id")
        
        # Discussion indexes
        await database.db.discussions.create_index("course_id")
        await database.db.discussions.create_index("user_id")
        
        # Certificate indexes
        await database.db.certificates.create_index("certificate_id", unique=True)
        await database.db.certificates.create_index([("user_id", 1), ("course_id", 1)])
        
        print("✓ Database indexes created successfully")
    except Exception as e:
        print(f"⚠ Warning: Some indexes may already exist or failed to create: {e}")
        # Continue anyway - indexes might already exist


def get_database() -> AsyncIOMotorDatabase:
    """Get database instance"""
    return database.db

