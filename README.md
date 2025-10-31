# Learning Management System (LMS) Backend

A comprehensive Learning Management System backend built with FastAPI and MongoDB, featuring advanced features including user authentication, courses, lessons, assignments, quizzes, discussions, file uploads, certificates, and analytics.

## Features

### Core Features
- **User Authentication & Authorization**: JWT-based authentication with role-based access control (Student, Instructor, Admin)
- **Course Management**: Create, update, and manage courses with multiple status levels (draft, published, archived)
- **Lesson Management**: Organize course content with lessons, video URLs, and attachments
- **Enrollment System**: Students can enroll in courses with automatic progress tracking
- **Progress Tracking**: Real-time tracking of lesson completion and course progress

### Advanced Features
- **Assignment System**: Create assignments, accept submissions, and provide grades with feedback
- **Quiz System**: Auto-graded quizzes with multiple question types (multiple choice, true/false, short answer, essay)
- **Discussion Forums**: Course-based discussion threads with replies and voting system
- **File Upload/Download**: Secure file handling with validation and access control
- **Certificate Generation**: Automatic PDF certificate generation upon course completion
- **Analytics Dashboard**: Comprehensive analytics for courses, students, and instructors

## Technology Stack

- **Framework**: FastAPI 0.104.1
- **Database**: MongoDB with Motor (async driver)
- **Authentication**: JWT with python-jose
- **Password Hashing**: bcrypt via passlib
- **File Handling**: aiofiles for async file operations
- **PDF Generation**: ReportLab for certificates

## Project Structure

```
learning-management-system/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration settings
│   ├── database.py             # MongoDB connection & indexes
│   ├── dependencies.py         # Dependency injection & auth
│   ├── models/                 # Pydantic models
│   │   ├── user.py
│   │   ├── course.py
│   │   ├── lesson.py
│   │   ├── enrollment.py
│   │   ├── assignment.py
│   │   ├── quiz.py
│   │   ├── discussion.py
│   │   ├── certificate.py
│   │   └── file.py
│   ├── routers/                # API endpoints
│   │   ├── users.py
│   │   ├── courses.py
│   │   ├── lessons.py
│   │   ├── enrollments.py
│   │   ├── assignments.py
│   │   ├── quizzes.py
│   │   ├── discussions.py
│   │   ├── files.py
│   │   ├── certificates.py
│   │   └── analytics.py
│   ├── services/               # Business logic
│   │   ├── progress_service.py
│   │   ├── quiz_service.py
│   │   ├── certificate_service.py
│   │   └── analytics_service.py
│   └── utils/                  # Utilities
│       ├── auth.py
│       ├── validators.py
│       ├── pagination.py
│       └── file_handler.py
├── uploads/                    # File storage
├── requirements.txt
├── .env.example
└── README.md
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- MongoDB 4.4+

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd learning-management-system
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the root directory:

```env
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=lms_database

# JWT Configuration
JWT_SECRET_KEY=your-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload Configuration
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760  # 10MB in bytes

# Application Configuration
DEBUG=True
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8000"]
```

### Step 5: Start MongoDB
Make sure MongoDB is running on your system:

```bash
# On Windows (if installed as service)
net start MongoDB

# On macOS
brew services start mongodb-community

# On Linux
sudo systemctl start mongod
```

### Step 6: Run the Application
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the application is running, you can access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## API Endpoints Overview

### Authentication & Users
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/users/me` - Get current user profile
- `PUT /api/users/me` - Update current user profile
- `GET /api/users/{user_id}` - Get user by ID
- `GET /api/users` - List all users (admin only)

### Courses
- `POST /api/courses` - Create a new course (instructor/admin)
- `GET /api/courses` - List all courses (with filters)
- `GET /api/courses/{course_id}` - Get course details
- `PUT /api/courses/{course_id}` - Update course
- `DELETE /api/courses/{course_id}` - Delete course
- `GET /api/courses/{course_id}/students` - Get enrolled students

### Lessons
- `POST /api/courses/{course_id}/lessons` - Create lesson
- `GET /api/courses/{course_id}/lessons` - List lessons
- `GET /api/lessons/{lesson_id}` - Get lesson details
- `PUT /api/lessons/{lesson_id}` - Update lesson
- `DELETE /api/lessons/{lesson_id}` - Delete lesson
- `POST /api/lessons/{lesson_id}/complete` - Mark lesson as completed

### Enrollments
- `POST /api/courses/{course_id}/enroll` - Enroll in a course
- `GET /api/enrollments/me` - Get my enrollments
- `DELETE /api/enrollments/{enrollment_id}` - Unenroll from course
- `GET /api/courses/{course_id}/progress` - Get course progress

### Assignments
- `POST /api/courses/{course_id}/assignments` - Create assignment
- `GET /api/courses/{course_id}/assignments` - List assignments
- `GET /api/assignments/{assignment_id}` - Get assignment details
- `POST /api/assignments/{assignment_id}/submit` - Submit assignment
- `PUT /api/assignments/{assignment_id}/submissions/{submission_id}/grade` - Grade submission
- `GET /api/assignments/{assignment_id}/submissions` - List all submissions

### Quizzes
- `POST /api/courses/{course_id}/quizzes` - Create quiz
- `GET /api/courses/{course_id}/quizzes` - List quizzes
- `GET /api/quizzes/{quiz_id}` - Get quiz details
- `POST /api/quizzes/{quiz_id}/submit` - Submit quiz (auto-graded)
- `GET /api/quizzes/{quiz_id}/results` - Get quiz results
- `GET /api/quizzes/{quiz_id}/attempts` - List all attempts (instructor)

### Discussions
- `POST /api/courses/{course_id}/discussions` - Create discussion
- `GET /api/courses/{course_id}/discussions` - List discussions
- `GET /api/discussions/{discussion_id}` - Get discussion details
- `POST /api/discussions/{discussion_id}/reply` - Reply to discussion
- `POST /api/discussions/{discussion_id}/vote` - Vote on discussion
- `DELETE /api/discussions/{discussion_id}` - Delete discussion

### Files
- `POST /api/files/upload` - Upload file
- `GET /api/files/{file_id}` - Download file
- `DELETE /api/files/{file_id}` - Delete file
- `GET /api/files/user/me` - Get my uploaded files

### Certificates
- `GET /api/courses/{course_id}/certificate` - Get/generate certificate
- `GET /api/certificates/{certificate_id}` - View certificate
- `GET /api/certificates/{certificate_id}/download` - Download certificate PDF
- `GET /api/certificates/verify/{certificate_id}` - Verify certificate

### Analytics
- `GET /api/analytics/courses/{course_id}` - Course analytics
- `GET /api/analytics/students/{user_id}` - Student analytics
- `GET /api/analytics/dashboard` - Admin dashboard stats
- `GET /api/analytics/instructor/courses` - Instructor courses overview
- `GET /api/analytics/me` - My analytics

## Usage Examples

### 1. Register a New User
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123",
    "full_name": "John Doe",
    "role": "student"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/auth/login?email=student@example.com&password=password123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Create a Course (Instructor)
```bash
curl -X POST "http://localhost:8000/api/courses" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Introduction to Python",
    "description": "Learn Python from scratch",
    "level": "beginner",
    "status": "published"
  }'
```

### 4. Enroll in a Course
```bash
curl -X POST "http://localhost:8000/api/courses/{course_id}/enroll" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 5. Create a Quiz
```bash
curl -X POST "http://localhost:8000/api/courses/{course_id}/quizzes" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python Basics Quiz",
    "description": "Test your Python knowledge",
    "passing_score": 70,
    "max_attempts": 2,
    "questions": [
      {
        "question_text": "What is Python?",
        "question_type": "multiple_choice",
        "options": ["A programming language", "A snake", "A framework"],
        "correct_answer": "A programming language",
        "points": 10
      }
    ]
  }'
```

### 6. Submit a Quiz
```bash
curl -X POST "http://localhost:8000/api/quizzes/{quiz_id}/submit" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "answers": [
      {
        "question_id": "question_id_here",
        "answer": "A programming language"
      }
    ]
  }'
```

## User Roles & Permissions

### Student
- Enroll in published courses
- View lessons and course content
- Submit assignments and take quizzes
- Participate in discussions
- View own progress and certificates
- Upload files related to assignments

### Instructor
- All student permissions
- Create, update, and delete own courses
- Create lessons, assignments, and quizzes
- Grade student submissions
- View course analytics
- Manage course discussions

### Admin
- All instructor permissions
- Manage all users
- Access to all courses
- View system-wide analytics
- Delete any content

## Database Indexes

The application automatically creates the following indexes for optimal performance:

- `users.email` (unique)
- `enrollments.user_id` and `enrollments.course_id` (compound unique)
- `courses.instructor_id`
- `lessons.course_id`
- `assignments.course_id`
- `quizzes.course_id`
- `discussions.course_id`
- `certificates.certificate_id` (unique)

## File Upload Limits

- Maximum file size: 10MB (configurable)
- Allowed file types:
  - Documents: pdf, doc, docx, txt, rtf, odt
  - Images: jpg, jpeg, png, gif, webp, svg
  - Videos: mp4, avi, mov, wmv, flv, webm
  - Archives: zip, rar, 7z, tar, gz

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control
- File type validation
- File size limits
- CORS configuration
- Secure file storage with unique filenames

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Formatting
```bash
# Install formatting tools
pip install black isort

# Format code
black app/
isort app/
```

## Production Deployment

### Environment Variables
Make sure to set secure values for production:
- Use a strong `JWT_SECRET_KEY`
- Set `DEBUG=False`
- Configure proper `CORS_ORIGINS`
- Use a production MongoDB instance

### Running with Gunicorn
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment (Optional)
Create a `Dockerfile`:
```dockerfile
FROM python:3.9

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t lms-backend .
docker run -p 8000:8000 --env-file .env lms-backend
```

## Troubleshooting

### MongoDB Connection Error
- Ensure MongoDB is running
- Check `MONGODB_URL` in `.env`
- Verify network connectivity

### JWT Token Invalid
- Check if `JWT_SECRET_KEY` matches between sessions
- Ensure token hasn't expired (default 30 minutes)

### File Upload Fails
- Check `UPLOAD_DIR` permissions
- Verify file size is within `MAX_FILE_SIZE`
- Check file type is in allowed list

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.

## Changelog

### Version 1.0.0
- Initial release with all core features
- User authentication and authorization
- Course, lesson, and enrollment management
- Assignment and quiz system with auto-grading
- Discussion forums
- File upload/download
- Certificate generation
- Analytics dashboard

