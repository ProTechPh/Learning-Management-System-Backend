# Database Seeder Documentation

## Overview
This document describes the database seeder for the Learning Management System. The seeder populates the MongoDB database with realistic sample data for development and testing purposes.

## Database Structure

### Collections Created:
- **users** - System users (admin, instructors, students)
- **courses** - Educational courses
- **lessons** - Course lessons/modules
- **assignments** - Course assignments
- **quizzes** - Quizzes with questions and answers
- **enrollments** - Student course enrollments
- **discussions** - Discussion forum posts

## Running the Seeder

### Prerequisites
Ensure you have the following installed:
- Python 3.8+
- MongoDB (running on localhost:27017 or configured in settings)
- Required Python packages (see requirements.txt)

### Installation
```bash
pip install -r requirements.txt
```

### Execute Seeder
```bash
python seed_database.py
```

### Configuration
The seeder uses the configuration from `app/config.py`:
- **MONGODB_URL**: MongoDB connection string (default: `mongodb://localhost:27017`)
- **MONGODB_DB_NAME**: Database name (default: `lms_database`)

## Seeded Data Summary

### Users (9 total)

#### Admin (1)
- **Email**: admin@lms.com
- **Password**: admin123
- **Role**: admin
- **Full Name**: System Administrator

#### Instructors (3)
1. **Dr. John Doe**
   - Email: john.doe@lms.com
   - Password: instructor123
   - Specialization: Web Development & Software Engineering

2. **Prof. Jane Smith**
   - Email: jane.smith@lms.com
   - Password: instructor123
   - Specialization: Data Science & Machine Learning

3. **Dr. Michael Chen**
   - Email: michael.chen@lms.com
   - Password: instructor123
   - Specialization: Mobile App Development

#### Students (5)
1. **Alice Johnson** - alice.johnson@student.com
2. **Bob Williams** - bob.williams@student.com
3. **Carol Brown** - carol.brown@student.com
4. **David Lee** - david.lee@student.com
5. **Emily Davis** - emily.davis@student.com

All students use password: `student123`

### Courses (5 total)

1. **Complete Web Development Bootcamp**
   - Instructor: Dr. John Doe
   - Category: Web Development
   - Level: Beginner
   - Status: Published
   - Lessons: 5

2. **Data Science and Machine Learning A-Z**
   - Instructor: Prof. Jane Smith
   - Category: Data Science
   - Level: Intermediate
   - Status: Published
   - Lessons: 4

3. **iOS App Development with Swift**
   - Instructor: Dr. Michael Chen
   - Category: Mobile Development
   - Level: Intermediate
   - Status: Published
   - Lessons: 3

4. **Advanced Python Programming**
   - Instructor: Dr. John Doe
   - Category: Programming
   - Level: Advanced
   - Status: Published
   - Lessons: 2

5. **Introduction to Cloud Computing**
   - Instructor: Prof. Jane Smith
   - Category: Cloud Computing
   - Level: Beginner
   - Status: Draft (not published yet)

### Lessons (14 total)
Each course has multiple lessons with:
- Video URLs
- Duration information
- Structured content
- Order sequencing
- Preview availability (first 1-2 lessons typically free)

### Assignments (4 total)
1. Build a Personal Portfolio Website (Web Dev Course)
2. JavaScript Calculator Project (Web Dev Course)
3. Data Analysis Project (Data Science Course)
4. iOS Weather App (iOS Course)

Each assignment includes:
- Due dates
- Maximum scores
- Detailed instructions
- Late submission policies

### Quizzes (3 total)
1. **HTML & CSS Fundamentals Quiz** (Web Dev)
   - 5 questions
   - Multiple choice, true/false, short answer
   - Time limit: 30 minutes
   
2. **Python Basics Assessment** (Data Science)
   - 3 questions
   - Time limit: 45 minutes
   
3. **Swift Fundamentals Quiz** (iOS Development)
   - 2 questions
   - Time limit: 25 minutes

### Enrollments (8 total)
Students are enrolled in various courses with different progress levels:
- Progress tracking (percentage completed)
- Completed lessons lists
- Last accessed timestamps
- Active enrollment status

### Discussions (7 total)
Forum discussions with:
- Various topics and questions
- Instructor and student posts
- Pinned posts
- Resolved/unresolved status
- Upvote counts
- Tags for categorization

## Data Relationships

```
User (Instructor) ──┬─→ Course ──┬─→ Lesson
                    │            ├─→ Assignment
                    │            └─→ Quiz
                    │
User (Student) ─────┼─→ Enrollment → Course
                    │
                    └─→ Discussion → Course
```

## Verifying Seeded Data

### Using MongoDB MCP Tools

1. **List all collections:**
```python
mcp_MongoDB_list-collections(database="lms_database")
```

2. **Count documents:**
```python
# Count users
mcp_MongoDB_count(database="lms_database", collection="users", query={})

# Count courses
mcp_MongoDB_count(database="lms_database", collection="courses", query={})
```

3. **Query sample data:**
```python
# Get all users
mcp_MongoDB_find(
    database="lms_database",
    collection="users",
    filter={},
    projection={"email": 1, "full_name": 1, "role": 1}
)

# Get published courses
mcp_MongoDB_find(
    database="lms_database",
    collection="courses",
    filter={"status": "published"},
    projection={"title": 1, "category": 1, "level": 1}
)
```

### Using MongoDB Shell

```bash
# Connect to MongoDB
mongo

# Use the database
use lms_database

# View collections
show collections

# Count documents
db.users.count()
db.courses.count()
db.lessons.count()

# Query data
db.users.find({role: "instructor"})
db.courses.find({status: "published"})
db.enrollments.find({}, {user_id: 1, course_id: 1, progress_percentage: 1})
```

## Clearing the Database

The seeder automatically clears existing data before seeding. If you want to manually clear the database:

### Option 1: Re-run the seeder
```bash
python seed_database.py
```

### Option 2: Use MongoDB MCP Tools
```python
# Delete all documents from a collection
mcp_MongoDB_delete-many(database="lms_database", collection="users", filter={})
mcp_MongoDB_delete-many(database="lms_database", collection="courses", filter={})
# ... repeat for other collections
```

### Option 3: Drop the entire database
```python
mcp_MongoDB_drop-database(database="lms_database")
```

## Customizing the Seeder

To add or modify seeded data, edit `seed_database.py`:

1. **Add more users**: Modify the `seed_users()` function
2. **Add more courses**: Modify the `seed_courses()` function
3. **Add more lessons**: Modify the `seed_lessons()` function
4. **Adjust relationships**: Modify enrollment and discussion functions

## Testing with Seeded Data

### Login Credentials for Testing

**Admin:**
- Email: admin@lms.com
- Password: admin123

**Instructor (Web Dev):**
- Email: john.doe@lms.com
- Password: instructor123

**Student:**
- Email: alice.johnson@student.com
- Password: student123

### API Testing
Use the seeded data to test API endpoints:

```bash
# Login as student
curl -X POST http://localhost:8000/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"email": "alice.johnson@student.com", "password": "student123"}'

# Get courses
curl -X GET http://localhost:8000/api/courses \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get enrolled courses
curl -X GET http://localhost:8000/api/enrollments/my \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Troubleshooting

### Issue: Module not found errors
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: MongoDB connection failed
**Solution**: Ensure MongoDB is running
```bash
# Check if MongoDB is running
mongo --eval "db.adminCommand('ping')"

# Start MongoDB (if not running)
# Windows: Start MongoDB service
# Linux/Mac: sudo service mongod start
```

### Issue: bcrypt version compatibility
**Solution**: Install compatible bcrypt version
```bash
pip install bcrypt==4.0.1
```

### Issue: Unicode errors on Windows
**Solution**: The seeder has been updated to avoid Unicode emoji characters. If you still encounter issues, set your terminal encoding:
```bash
chcp 65001  # UTF-8 encoding for Windows CMD
```

## Notes

- All passwords are hashed using bcrypt for security
- Timestamps use realistic date ranges (courses created 15-90 days ago)
- Student progress varies realistically (0-80% completion)
- Discussion posts have varied engagement (upvotes, resolved status)
- Some courses are drafts to test filtering functionality
- Avatar URLs use DiceBear API for placeholder images
- Course thumbnails use Unsplash placeholder images

## Next Steps

After seeding:
1. Start the FastAPI application
2. Test authentication with seeded credentials
3. Explore course enrollment flows
4. Test quiz and assignment submissions
5. Verify analytics and progress tracking

## Support

For issues or questions about the seeder:
1. Check MongoDB connection and credentials
2. Verify all dependencies are installed
3. Check database logs for errors
4. Ensure sufficient disk space for MongoDB

---

**Last Updated**: October 31, 2025
**Database Version**: MongoDB 4.6+
**Python Version**: 3.8+

