# Learning Management System - Database Summary

## Database Setup Complete ✓

The MongoDB database has been successfully set up and seeded with comprehensive sample data.

## Database Information

- **Database Name**: `lms_database`
- **MongoDB URL**: `mongodb://localhost:27017`
- **Total Collections**: 7

## Collections Overview

| Collection | Document Count | Description |
|------------|---------------|-------------|
| users | 9 | System users (1 admin, 3 instructors, 5 students) |
| courses | 5 | Educational courses across multiple categories |
| lessons | 14 | Course lessons with video content and materials |
| assignments | 4 | Course assignments with due dates |
| quizzes | 3 | Interactive quizzes with questions and answers |
| enrollments | 8 | Student course enrollments with progress tracking |
| discussions | 7 | Discussion forum posts and threads |

## Quick Start - Test Credentials

### Admin Access
```
Email: admin@lms.com
Password: admin123
Role: admin
```

### Instructor Access
```
Email: john.doe@lms.com
Password: instructor123
Role: instructor
Teaches: Web Development
```

### Student Access
```
Email: alice.johnson@student.com
Password: student123
Role: student
Enrolled in: 2 courses (Web Dev, Data Science)
```

## Sample Data Overview

### Published Courses Available

1. **Complete Web Development Bootcamp**
   - 5 lessons
   - 2 assignments
   - 1 quiz
   - Beginner level

2. **Data Science and Machine Learning A-Z**
   - 4 lessons
   - 1 assignment
   - 1 quiz
   - Intermediate level

3. **iOS App Development with Swift**
   - 3 lessons
   - 1 assignment
   - 1 quiz
   - Intermediate level

4. **Advanced Python Programming**
   - 2 lessons
   - Advanced level

## MongoDB MCP Tools Usage

### View All Data

```python
# List databases
mcp_MongoDB_list-databases()

# List collections in lms_database
mcp_MongoDB_list-collections(database="lms_database")

# Count documents
mcp_MongoDB_count(database="lms_database", collection="users", query={})
mcp_MongoDB_count(database="lms_database", collection="courses", query={})
```

### Query Sample Data

```python
# Get all instructors
mcp_MongoDB_find(
    database="lms_database",
    collection="users",
    filter={"role": "instructor"},
    projection={"email": 1, "full_name": 1}
)

# Get published courses
mcp_MongoDB_find(
    database="lms_database",
    collection="courses",
    filter={"status": "published"},
    projection={"title": 1, "category": 1, "level": 1}
)

# Get student enrollments with progress
mcp_MongoDB_find(
    database="lms_database",
    collection="enrollments",
    filter={},
    projection={"progress_percentage": 1, "status": 1}
)
```

### Get Course Details

```python
# Get course schema
mcp_MongoDB_collection-schema(
    database="lms_database",
    collection="courses"
)

# Get lessons for a specific course
mcp_MongoDB_find(
    database="lms_database",
    collection="lessons",
    filter={"course_id": {"$exists": True}},
    sort={"order": 1}
)
```

### Aggregate Data

```python
# Count enrollments per course
mcp_MongoDB_aggregate(
    database="lms_database",
    collection="enrollments",
    pipeline=[
        {"$group": {
            "_id": "$course_id",
            "total_enrollments": {"$sum": 1}
        }}
    ]
)

# Get average quiz scores
mcp_MongoDB_aggregate(
    database="lms_database",
    collection="quiz_attempts",
    pipeline=[
        {"$group": {
            "_id": "$quiz_id",
            "avg_score": {"$avg": "$score"}
        }}
    ]
)
```

## Database Indexes

Indexes have been created for optimal query performance:

```python
# View indexes on a collection
mcp_MongoDB_collection-indexes(
    database="lms_database",
    collection="users"
)
```

### Key Indexes:
- **users**: email (unique)
- **courses**: instructor_id, status
- **enrollments**: user_id + course_id (unique), user_id, course_id
- **lessons**: course_id, course_id + order
- **assignments**: course_id, due_date
- **quizzes**: course_id
- **discussions**: course_id, user_id
- **certificates**: certificate_id (unique), user_id + course_id

## Database Statistics

```python
# Get database statistics
mcp_MongoDB_db-stats(database="lms_database")

# Get collection size
mcp_MongoDB_collection-storage-size(
    database="lms_database",
    collection="users"
)
```

## Advanced Queries

### Find Students Enrolled in Multiple Courses

```python
mcp_MongoDB_aggregate(
    database="lms_database",
    collection="enrollments",
    pipeline=[
        {"$group": {
            "_id": "$user_id",
            "course_count": {"$sum": 1}
        }},
        {"$match": {"course_count": {"$gt": 1}}}
    ]
)
```

### Get Courses with Most Discussions

```python
mcp_MongoDB_aggregate(
    database="lms_database",
    collection="discussions",
    pipeline=[
        {"$group": {
            "_id": "$course_id",
            "discussion_count": {"$sum": 1}
        }},
        {"$sort": {"discussion_count": -1}},
        {"$limit": 5}
    ]
)
```

### Find Overdue Assignments

```python
from datetime import datetime

mcp_MongoDB_find(
    database="lms_database",
    collection="assignments",
    filter={"due_date": {"$lt": datetime.utcnow()}},
    projection={"title": 1, "due_date": 1, "course_id": 1}
)
```

## Data Management Operations

### Insert New Data

```python
# Add a new student
mcp_MongoDB_insert-many(
    database="lms_database",
    collection="users",
    documents=[{
        "email": "new.student@example.com",
        "full_name": "New Student",
        "role": "student",
        "hashed_password": "hashed_password_here",
        "is_active": True,
        "created_at": datetime.utcnow()
    }]
)
```

### Update Existing Data

```python
# Update course status to published
mcp_MongoDB_update-many(
    database="lms_database",
    collection="courses",
    filter={"status": "draft"},
    update={"$set": {"status": "published"}}
)
```

### Delete Data

```python
# Delete a specific enrollment
mcp_MongoDB_delete-many(
    database="lms_database",
    collection="enrollments",
    filter={"_id": ObjectId("course_id_here")}
)
```

## Backup and Restore

### Export Data

```python
# Export all users
mcp_MongoDB_export(
    database="lms_database",
    collection="users",
    exportTitle="users_backup",
    exportTarget=[{
        "name": "find",
        "arguments": {"filter": {}}
    }],
    jsonExportFormat="relaxed"
)
```

## Schema Inspection

```python
# Get detailed schema for any collection
mcp_MongoDB_collection-schema(
    database="lms_database",
    collection="courses",
    sampleSize=50
)
```

## Performance Monitoring

### Check Query Performance

```python
# Explain query plan
mcp_MongoDB_explain(
    database="lms_database",
    collection="courses",
    method=[{
        "name": "find",
        "arguments": {
            "filter": {"status": "published"},
            "sort": {"created_at": -1}
        }
    }],
    verbosity="executionStats"
)
```

## Maintenance Tasks

### Create Additional Indexes

```python
# Create index on course title for text search
mcp_MongoDB_create-index(
    database="lms_database",
    collection="courses",
    definition=[{
        "type": "classic",
        "keys": {"title": "text", "description": "text"}
    }],
    name="text_search_index"
)
```

### Drop Unused Indexes

```python
# Drop an index
mcp_MongoDB_drop-index(
    database="lms_database",
    collection="courses",
    indexName="old_index_name"
)
```

## Reset Database

To reset the database and re-seed:

```bash
# Run the seeder script
python seed_database.py
```

Or use MongoDB MCP:

```python
# Drop all collections
mcp_MongoDB_drop-collection(database="lms_database", collection="users")
mcp_MongoDB_drop-collection(database="lms_database", collection="courses")
# ... etc

# Or drop entire database
mcp_MongoDB_drop-database(database="lms_database")
```

## Integration with Application

The seeded data is ready for use with your FastAPI application:

1. **Start the API server:**
   ```bash
   uvicorn app.main:app --reload
   ```

2. **Access API documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Test authentication:**
   ```bash
   curl -X POST http://localhost:8000/api/users/login \
     -H "Content-Type: application/json" \
     -d '{"email": "alice.johnson@student.com", "password": "student123"}'
   ```

## Troubleshooting

### Check MongoDB Connection

```python
# Verify connection
mcp_MongoDB_list-databases()
```

### Check Database Logs

```python
# View recent MongoDB logs
mcp_MongoDB_mongodb-logs(limit=50, type="global")
```

### Verify Data Integrity

```python
# Check for orphaned enrollments (enrollments without users)
mcp_MongoDB_aggregate(
    database="lms_database",
    collection="enrollments",
    pipeline=[
        {
            "$lookup": {
                "from": "users",
                "localField": "user_id",
                "foreignField": "_id",
                "as": "user"
            }
        },
        {"$match": {"user": {"$size": 0}}}
    ]
)
```

## Next Steps

1. ✅ Database setup complete
2. ✅ Sample data seeded
3. ✅ Indexes created
4. 🔄 Test API endpoints with seeded data
5. 🔄 Verify user authentication
6. 🔄 Test course enrollment flows
7. 🔄 Validate quiz and assignment submissions

---

**Database Setup Date**: October 31, 2025
**MongoDB Version**: 4.6+
**Total Documents**: 50+
**Status**: ✅ Ready for Development

