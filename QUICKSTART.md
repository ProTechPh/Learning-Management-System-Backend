# Quick Start Guide

Get your LMS backend up and running in 5 minutes!

## Prerequisites
- Python 3.8+
- MongoDB installed and running

## Quick Setup

### 1. Install MongoDB
**Windows**: Download from [MongoDB Download Center](https://www.mongodb.com/try/download/community)
**macOS**: `brew install mongodb-community`
**Linux**: `sudo apt-get install mongodb`

### 2. Setup Project
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env  # Windows
# or
cp .env.example .env    # macOS/Linux
```

### 3. Start MongoDB
```bash
# Windows
net start MongoDB

# macOS
brew services start mongodb-community

# Linux
sudo systemctl start mongod
```

### 4. Run the Application
```bash
uvicorn app.main:app --reload
```

### 5. Access the API
- **API Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## First Steps

### 1. Register a Student
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@test.com",
    "password": "password123",
    "full_name": "Test Student",
    "role": "student"
  }'
```

### 2. Register an Instructor
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "instructor@test.com",
    "password": "password123",
    "full_name": "Test Instructor",
    "role": "instructor"
  }'
```

### 3. Login
```bash
curl -X POST "http://localhost:8000/api/auth/login?email=instructor@test.com&password=password123"
```

Save the `access_token` from the response.

### 4. Create a Course
```bash
curl -X POST "http://localhost:8000/api/courses" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Introduction to Python Programming",
    "description": "Learn Python from scratch",
    "level": "beginner",
    "status": "published",
    "category": "Programming"
  }'
```

### 5. Explore via Swagger UI
Go to http://localhost:8000/docs and use the interactive interface!

## Common Tasks

### View All Courses
Visit: http://localhost:8000/api/courses

### Enroll in a Course (as student)
```bash
curl -X POST "http://localhost:8000/api/courses/{course_id}/enroll" \
  -H "Authorization: Bearer STUDENT_TOKEN"
```

### Create a Lesson (as instructor)
```bash
curl -X POST "http://localhost:8000/api/courses/{course_id}/lessons" \
  -H "Authorization: Bearer INSTRUCTOR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Lesson 1: Python Basics",
    "content": "Introduction to Python variables and data types...",
    "order": 1
  }'
```

## Testing the Features

### Assignment Flow
1. Instructor creates assignment
2. Student submits assignment
3. Instructor grades submission

### Quiz Flow
1. Instructor creates quiz with questions
2. Student takes quiz
3. System auto-grades and returns results

### Discussion Flow
1. Any enrolled user creates discussion
2. Others reply and vote
3. Instructor can pin important discussions

### Certificate Flow
1. Student completes all lessons
2. Student submits assignments and passes quizzes
3. System generates certificate automatically
4. Student downloads PDF certificate

## Troubleshooting

**Can't connect to MongoDB?**
- Check if MongoDB is running: `mongod --version`
- Verify MONGODB_URL in .env file

**401 Unauthorized errors?**
- Make sure you're including the JWT token in the Authorization header
- Token format: `Authorization: Bearer YOUR_TOKEN`

**Module not found errors?**
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

**Port 8000 already in use?**
- Change the port: `uvicorn app.main:app --reload --port 8001`

## Next Steps

1. Read the full README.md for detailed API documentation
2. Explore the Swagger UI at /docs
3. Check out the analytics endpoints for insights
4. Test the certificate generation feature

## Support

For detailed documentation, see README.md
For issues, check the logs in the console where uvicorn is running

