from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection

app = FastAPI(
    title="Learning Management System API",
    description="A comprehensive LMS backend with FastAPI and MongoDB",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Connect to database on startup"""
    await connect_to_mongo()


@app.on_event("shutdown")
async def shutdown_event():
    """Close database connection on shutdown"""
    await close_mongo_connection()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Learning Management System API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# Import and include routers
from app.routers import (
    users, courses, lessons, enrollments, 
    assignments, quizzes, discussions, files,
    certificates, analytics
)

app.include_router(users.router, prefix="/api", tags=["Authentication & Users"])
app.include_router(courses.router, prefix="/api", tags=["Courses"])
app.include_router(lessons.router, prefix="/api", tags=["Lessons"])
app.include_router(enrollments.router, prefix="/api", tags=["Enrollments"])
app.include_router(assignments.router, prefix="/api", tags=["Assignments"])
app.include_router(quizzes.router, prefix="/api", tags=["Quizzes"])
app.include_router(discussions.router, prefix="/api", tags=["Discussions"])
app.include_router(files.router, prefix="/api", tags=["Files"])
app.include_router(certificates.router, prefix="/api", tags=["Certificates"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])

