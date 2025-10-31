"""
Database Seeder for Learning Management System
Seeds the MongoDB database with sample data for users, courses, lessons, assignments, quizzes, enrollments, and discussions.
"""

import asyncio
from datetime import datetime, timedelta
from bson import ObjectId
from passlib.context import CryptContext
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def seed_database():
    """Main function to seed the database"""
    print("[*] Starting database seeding...")
    
    # Connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    # Clear existing data (optional - comment out if you want to keep existing data)
    print("[*] Clearing existing data...")
    await db.users.delete_many({})
    await db.courses.delete_many({})
    await db.lessons.delete_many({})
    await db.assignments.delete_many({})
    await db.quizzes.delete_many({})
    await db.enrollments.delete_many({})
    await db.discussions.delete_many({})
    await db.certificates.delete_many({})
    
    # Seed Users
    print("[*] Seeding users...")
    users = await seed_users(db)
    
    # Seed Courses
    print("[*] Seeding courses...")
    courses = await seed_courses(db, users)
    
    # Seed Lessons
    print("[*] Seeding lessons...")
    lessons = await seed_lessons(db, courses)
    
    # Seed Assignments
    print("[*] Seeding assignments...")
    assignments = await seed_assignments(db, courses, users)
    
    # Seed Quizzes
    print("[*] Seeding quizzes...")
    quizzes = await seed_quizzes(db, courses, users)
    
    # Seed Enrollments
    print("[*] Seeding enrollments...")
    enrollments = await seed_enrollments(db, users, courses, lessons)
    
    # Seed Discussions
    print("[*] Seeding discussions...")
    discussions = await seed_discussions(db, users, courses)
    
    # Close connection
    client.close()
    
    print("[+] Database seeding completed successfully!")
    print(f"   - {len(users)} users created")
    print(f"   - {len(courses)} courses created")
    print(f"   - {len(lessons)} lessons created")
    print(f"   - {len(assignments)} assignments created")
    print(f"   - {len(quizzes)} quizzes created")
    print(f"   - {len(enrollments)} enrollments created")
    print(f"   - {len(discussions)} discussion posts created")


async def seed_users(db):
    """Seed users (admin, instructors, students)"""
    users = []
    
    # Admin
    admin = {
        "_id": ObjectId(),
        "email": "admin@lms.com",
        "full_name": "System Administrator",
        "role": "admin",
        "hashed_password": pwd_context.hash("admin123"),
        "bio": "System administrator managing the LMS platform",
        "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=admin",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    users.append(admin)
    
    # Instructors
    instructors = [
        {
            "_id": ObjectId(),
            "email": "john.doe@lms.com",
            "full_name": "Dr. John Doe",
            "role": "instructor",
            "hashed_password": pwd_context.hash("instructor123"),
            "bio": "Computer Science Professor with 15 years of teaching experience. Specializes in web development and software engineering.",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=john",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "email": "jane.smith@lms.com",
            "full_name": "Prof. Jane Smith",
            "role": "instructor",
            "hashed_password": pwd_context.hash("instructor123"),
            "bio": "Data Science expert and AI researcher. Passionate about teaching machine learning and data analytics.",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=jane",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "email": "michael.chen@lms.com",
            "full_name": "Dr. Michael Chen",
            "role": "instructor",
            "hashed_password": pwd_context.hash("instructor123"),
            "bio": "Mobile app developer and instructor with expertise in iOS and Android development.",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=michael",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    users.extend(instructors)
    
    # Students
    students = [
        {
            "_id": ObjectId(),
            "email": "alice.johnson@student.com",
            "full_name": "Alice Johnson",
            "role": "student",
            "hashed_password": pwd_context.hash("student123"),
            "bio": "Computer Science student passionate about full-stack development",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=alice",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "email": "bob.williams@student.com",
            "full_name": "Bob Williams",
            "role": "student",
            "hashed_password": pwd_context.hash("student123"),
            "bio": "Aspiring data scientist with a background in mathematics",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=bob",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "email": "carol.brown@student.com",
            "full_name": "Carol Brown",
            "role": "student",
            "hashed_password": pwd_context.hash("student123"),
            "bio": "Mobile app enthusiast learning iOS and Android development",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=carol",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "email": "david.lee@student.com",
            "full_name": "David Lee",
            "role": "student",
            "hashed_password": pwd_context.hash("student123"),
            "bio": "Self-taught programmer exploring web technologies",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=david",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "_id": ObjectId(),
            "email": "emily.davis@student.com",
            "full_name": "Emily Davis",
            "role": "student",
            "hashed_password": pwd_context.hash("student123"),
            "bio": "UX/UI designer learning frontend development",
            "avatar_url": "https://api.dicebear.com/7.x/avataaars/svg?seed=emily",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    users.extend(students)
    
    # Insert users
    await db.users.insert_many(users)
    
    return users


async def seed_courses(db, users):
    """Seed courses"""
    instructors = [u for u in users if u["role"] == "instructor"]
    
    courses = [
        {
            "_id": ObjectId(),
            "title": "Complete Web Development Bootcamp",
            "description": "Master full-stack web development from scratch. Learn HTML, CSS, JavaScript, React, Node.js, and MongoDB.",
            "syllabus": "Week 1-2: HTML & CSS\nWeek 3-4: JavaScript Fundamentals\nWeek 5-6: React.js\nWeek 7-8: Node.js & Express\nWeek 9-10: MongoDB & Full-Stack Projects",
            "category": "Web Development",
            "level": "beginner",
            "thumbnail_url": "https://images.unsplash.com/photo-1593720213428-28a5b9e94613?w=500",
            "status": "published",
            "instructor_id": instructors[0]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=90),
            "updated_at": datetime.utcnow() - timedelta(days=5)
        },
        {
            "_id": ObjectId(),
            "title": "Data Science and Machine Learning A-Z",
            "description": "Comprehensive course covering Python, data analysis, visualization, machine learning algorithms, and deep learning.",
            "syllabus": "Module 1: Python Basics\nModule 2: NumPy & Pandas\nModule 3: Data Visualization\nModule 4: Machine Learning Algorithms\nModule 5: Deep Learning with TensorFlow",
            "category": "Data Science",
            "level": "intermediate",
            "thumbnail_url": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=500",
            "status": "published",
            "instructor_id": instructors[1]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=60),
            "updated_at": datetime.utcnow() - timedelta(days=3)
        },
        {
            "_id": ObjectId(),
            "title": "iOS App Development with Swift",
            "description": "Learn to build beautiful iOS applications using Swift and SwiftUI. From basics to App Store deployment.",
            "syllabus": "Chapter 1: Swift Fundamentals\nChapter 2: SwiftUI Basics\nChapter 3: Data Management\nChapter 4: Networking & APIs\nChapter 5: Publishing to App Store",
            "category": "Mobile Development",
            "level": "intermediate",
            "thumbnail_url": "https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?w=500",
            "status": "published",
            "instructor_id": instructors[2]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=45),
            "updated_at": datetime.utcnow() - timedelta(days=2)
        },
        {
            "_id": ObjectId(),
            "title": "Advanced Python Programming",
            "description": "Take your Python skills to the next level with advanced concepts, design patterns, and best practices.",
            "syllabus": "Part 1: Advanced OOP\nPart 2: Decorators & Generators\nPart 3: Concurrency\nPart 4: Testing & Debugging\nPart 5: Design Patterns",
            "category": "Programming",
            "level": "advanced",
            "thumbnail_url": "https://images.unsplash.com/photo-1526379095098-d400fd0bf935?w=500",
            "status": "published",
            "instructor_id": instructors[0]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=30),
            "updated_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "_id": ObjectId(),
            "title": "Introduction to Cloud Computing",
            "description": "Learn cloud computing fundamentals with AWS, Azure, and Google Cloud Platform.",
            "syllabus": "Module 1: Cloud Basics\nModule 2: AWS Services\nModule 3: Azure Overview\nModule 4: GCP Introduction\nModule 5: Cloud Architecture",
            "category": "Cloud Computing",
            "level": "beginner",
            "thumbnail_url": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=500",
            "status": "draft",
            "instructor_id": instructors[1]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=15),
            "updated_at": datetime.utcnow()
        }
    ]
    
    await db.courses.insert_many(courses)
    return courses


async def seed_lessons(db, courses):
    """Seed lessons for courses"""
    lessons = []
    
    # Lessons for Course 1: Web Development
    course1_lessons = [
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "Introduction to Web Development",
            "content": "Welcome to the Complete Web Development Bootcamp! In this lesson, we'll introduce you to the world of web development, what you'll learn, and the career opportunities available.",
            "order": 1,
            "video_url": "https://www.youtube.com/watch?v=example1",
            "duration_minutes": 15,
            "is_preview": True,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=80),
            "updated_at": datetime.utcnow() - timedelta(days=80)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "HTML Basics - Structure of Web Pages",
            "content": "Learn the fundamentals of HTML including tags, elements, attributes, and semantic HTML. We'll build your first web page together.",
            "order": 2,
            "video_url": "https://www.youtube.com/watch?v=example2",
            "duration_minutes": 45,
            "is_preview": True,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=78),
            "updated_at": datetime.utcnow() - timedelta(days=78)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "CSS Fundamentals - Styling Your Pages",
            "content": "Master CSS to make your web pages beautiful. Learn selectors, properties, box model, flexbox, and grid layout.",
            "order": 3,
            "video_url": "https://www.youtube.com/watch?v=example3",
            "duration_minutes": 60,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=75),
            "updated_at": datetime.utcnow() - timedelta(days=75)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "JavaScript Fundamentals",
            "content": "Introduction to JavaScript programming. Variables, data types, functions, and control structures.",
            "order": 4,
            "video_url": "https://www.youtube.com/watch?v=example4",
            "duration_minutes": 90,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=70),
            "updated_at": datetime.utcnow() - timedelta(days=70)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "DOM Manipulation and Events",
            "content": "Learn how to interact with web pages using JavaScript. DOM manipulation, event listeners, and dynamic content.",
            "order": 5,
            "video_url": "https://www.youtube.com/watch?v=example5",
            "duration_minutes": 75,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=65),
            "updated_at": datetime.utcnow() - timedelta(days=65)
        }
    ]
    lessons.extend(course1_lessons)
    
    # Lessons for Course 2: Data Science
    course2_lessons = [
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "title": "Introduction to Data Science",
            "content": "Overview of data science, its applications, and the tools we'll use throughout this course.",
            "order": 1,
            "video_url": "https://www.youtube.com/watch?v=example6",
            "duration_minutes": 20,
            "is_preview": True,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=55),
            "updated_at": datetime.utcnow() - timedelta(days=55)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "title": "Python for Data Science",
            "content": "Python basics tailored for data science. Libraries, Jupyter notebooks, and essential programming concepts.",
            "order": 2,
            "video_url": "https://www.youtube.com/watch?v=example7",
            "duration_minutes": 50,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=52),
            "updated_at": datetime.utcnow() - timedelta(days=52)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "title": "NumPy for Numerical Computing",
            "content": "Master NumPy arrays, operations, and vectorization for efficient numerical computing.",
            "order": 3,
            "video_url": "https://www.youtube.com/watch?v=example8",
            "duration_minutes": 65,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=48),
            "updated_at": datetime.utcnow() - timedelta(days=48)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "title": "Pandas for Data Analysis",
            "content": "Learn to manipulate and analyze data using Pandas DataFrames. Data cleaning, transformation, and analysis.",
            "order": 4,
            "video_url": "https://www.youtube.com/watch?v=example9",
            "duration_minutes": 80,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=44),
            "updated_at": datetime.utcnow() - timedelta(days=44)
        }
    ]
    lessons.extend(course2_lessons)
    
    # Lessons for Course 3: iOS Development
    course3_lessons = [
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "title": "Getting Started with iOS Development",
            "content": "Setup your development environment, Xcode, and create your first iOS app.",
            "order": 1,
            "video_url": "https://www.youtube.com/watch?v=example10",
            "duration_minutes": 30,
            "is_preview": True,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=40),
            "updated_at": datetime.utcnow() - timedelta(days=40)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "title": "Swift Programming Basics",
            "content": "Learn Swift language fundamentals: variables, constants, optionals, and control flow.",
            "order": 2,
            "video_url": "https://www.youtube.com/watch?v=example11",
            "duration_minutes": 55,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=37),
            "updated_at": datetime.utcnow() - timedelta(days=37)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "title": "SwiftUI Views and Layouts",
            "content": "Build user interfaces with SwiftUI. Views, stacks, lists, and navigation.",
            "order": 3,
            "video_url": "https://www.youtube.com/watch?v=example12",
            "duration_minutes": 70,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=33),
            "updated_at": datetime.utcnow() - timedelta(days=33)
        }
    ]
    lessons.extend(course3_lessons)
    
    # Lessons for Course 4: Advanced Python
    course4_lessons = [
        {
            "_id": ObjectId(),
            "course_id": courses[3]["_id"],
            "title": "Object-Oriented Programming Advanced Concepts",
            "content": "Deep dive into OOP: inheritance, polymorphism, composition, and SOLID principles.",
            "order": 1,
            "video_url": "https://www.youtube.com/watch?v=example13",
            "duration_minutes": 45,
            "is_preview": True,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=25),
            "updated_at": datetime.utcnow() - timedelta(days=25)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[3]["_id"],
            "title": "Decorators and Meta-programming",
            "content": "Master Python decorators, closures, and metaprogramming techniques.",
            "order": 2,
            "video_url": "https://www.youtube.com/watch?v=example14",
            "duration_minutes": 60,
            "is_preview": False,
            "attachments": [],
            "created_at": datetime.utcnow() - timedelta(days=22),
            "updated_at": datetime.utcnow() - timedelta(days=22)
        }
    ]
    lessons.extend(course4_lessons)
    
    await db.lessons.insert_many(lessons)
    return lessons


async def seed_assignments(db, courses, users):
    """Seed assignments for courses"""
    instructors = [u for u in users if u["role"] == "instructor"]
    
    assignments = [
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "Build a Personal Portfolio Website",
            "description": "Create a responsive personal portfolio website using HTML, CSS, and JavaScript.",
            "instructions": "Requirements:\n1. Use semantic HTML5\n2. Implement responsive design\n3. Include navigation, about, projects, and contact sections\n4. Add smooth scrolling and animations\n5. Deploy to GitHub Pages",
            "max_score": 100.0,
            "due_date": datetime.utcnow() + timedelta(days=14),
            "allow_late_submission": True,
            "created_by": instructors[0]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=7),
            "updated_at": datetime.utcnow() - timedelta(days=7)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "JavaScript Calculator Project",
            "description": "Build a functional calculator using vanilla JavaScript.",
            "instructions": "Create a calculator that can:\n1. Perform basic operations (+, -, *, /)\n2. Handle decimal numbers\n3. Clear and delete functions\n4. Keyboard support\n5. Clean, modern UI",
            "max_score": 100.0,
            "due_date": datetime.utcnow() + timedelta(days=21),
            "allow_late_submission": True,
            "created_by": instructors[0]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow() - timedelta(days=5)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "title": "Data Analysis Project",
            "description": "Analyze a real-world dataset using Pandas and create visualizations.",
            "instructions": "Choose a dataset from Kaggle and:\n1. Perform exploratory data analysis\n2. Clean and preprocess the data\n3. Create meaningful visualizations\n4. Draw insights and conclusions\n5. Submit Jupyter notebook",
            "max_score": 100.0,
            "due_date": datetime.utcnow() + timedelta(days=28),
            "allow_late_submission": True,
            "created_by": instructors[1]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=10),
            "updated_at": datetime.utcnow() - timedelta(days=10)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "title": "iOS Weather App",
            "description": "Create a weather application using SwiftUI and a weather API.",
            "instructions": "Build an app that:\n1. Fetches weather data from API\n2. Displays current weather and forecast\n3. Location-based weather\n4. Attractive UI with animations\n5. Error handling",
            "max_score": 100.0,
            "due_date": datetime.utcnow() + timedelta(days=30),
            "allow_late_submission": False,
            "created_by": instructors[2]["_id"],
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow() - timedelta(days=3)
        }
    ]
    
    await db.assignments.insert_many(assignments)
    return assignments


async def seed_quizzes(db, courses, users):
    """Seed quizzes for courses"""
    instructors = [u for u in users if u["role"] == "instructor"]
    
    quizzes = [
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "title": "HTML & CSS Fundamentals Quiz",
            "description": "Test your knowledge of HTML and CSS basics",
            "instructions": "Answer all questions to the best of your ability. You have 30 minutes to complete this quiz.",
            "time_limit_minutes": 30,
            "passing_score": 70.0,
            "max_attempts": 2,
            "show_correct_answers": True,
            "randomize_questions": False,
            "created_by": instructors[0]["_id"],
            "questions": [
                {
                    "question_id": str(ObjectId()),
                    "question_text": "What does HTML stand for?",
                    "question_type": "multiple_choice",
                    "options": [
                        "Hyper Text Markup Language",
                        "High Tech Modern Language",
                        "Home Tool Markup Language",
                        "Hyperlinks and Text Markup Language"
                    ],
                    "correct_answer": "Hyper Text Markup Language",
                    "points": 10.0,
                    "explanation": "HTML stands for Hyper Text Markup Language, which is the standard markup language for creating web pages."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "Which CSS property is used to change the text color?",
                    "question_type": "multiple_choice",
                    "options": [
                        "text-color",
                        "font-color",
                        "color",
                        "text-style"
                    ],
                    "correct_answer": "color",
                    "points": 10.0,
                    "explanation": "The 'color' property is used to set the color of text in CSS."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "Is HTML a programming language?",
                    "question_type": "true_false",
                    "options": ["True", "False"],
                    "correct_answer": "False",
                    "points": 10.0,
                    "explanation": "HTML is a markup language, not a programming language. It's used to structure content on the web."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "What is the purpose of the <head> element in HTML?",
                    "question_type": "short_answer",
                    "options": [],
                    "correct_answer": "Contains metadata and document information",
                    "points": 15.0,
                    "explanation": "The <head> element contains metadata about the HTML document, such as title, links to CSS files, and other document information."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "Which HTML element is used for the largest heading?",
                    "question_type": "multiple_choice",
                    "options": [
                        "<h1>",
                        "<h6>",
                        "<heading>",
                        "<head>"
                    ],
                    "correct_answer": "<h1>",
                    "points": 10.0,
                    "explanation": "<h1> is used for the largest heading, with <h6> being the smallest."
                }
            ],
            "created_at": datetime.utcnow() - timedelta(days=60),
            "updated_at": datetime.utcnow() - timedelta(days=60)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "title": "Python Basics Assessment",
            "description": "Evaluate your understanding of Python fundamentals",
            "instructions": "Complete all questions within the time limit. Good luck!",
            "time_limit_minutes": 45,
            "passing_score": 75.0,
            "max_attempts": 3,
            "show_correct_answers": True,
            "randomize_questions": False,
            "created_by": instructors[1]["_id"],
            "questions": [
                {
                    "question_id": str(ObjectId()),
                    "question_text": "What is the output of: print(type([]))?",
                    "question_type": "multiple_choice",
                    "options": [
                        "<class 'list'>",
                        "<class 'dict'>",
                        "<class 'tuple'>",
                        "<class 'array'>"
                    ],
                    "correct_answer": "<class 'list'>",
                    "points": 10.0,
                    "explanation": "Empty square brackets [] create a list in Python, so type([]) returns <class 'list'>."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "Which of the following is mutable in Python?",
                    "question_type": "multiple_choice",
                    "options": [
                        "Tuple",
                        "String",
                        "List",
                        "Integer"
                    ],
                    "correct_answer": "List",
                    "points": 10.0,
                    "explanation": "Lists are mutable in Python, meaning they can be modified after creation. Tuples and strings are immutable."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "Python is an interpreted language.",
                    "question_type": "true_false",
                    "options": ["True", "False"],
                    "correct_answer": "True",
                    "points": 10.0,
                    "explanation": "Python is an interpreted language, meaning code is executed line by line at runtime."
                }
            ],
            "created_at": datetime.utcnow() - timedelta(days=45),
            "updated_at": datetime.utcnow() - timedelta(days=45)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "title": "Swift Fundamentals Quiz",
            "description": "Test your Swift programming knowledge",
            "instructions": "Answer the questions about Swift programming language.",
            "time_limit_minutes": 25,
            "passing_score": 70.0,
            "max_attempts": 2,
            "show_correct_answers": True,
            "randomize_questions": False,
            "created_by": instructors[2]["_id"],
            "questions": [
                {
                    "question_id": str(ObjectId()),
                    "question_text": "What keyword is used to declare a constant in Swift?",
                    "question_type": "multiple_choice",
                    "options": [
                        "const",
                        "let",
                        "var",
                        "final"
                    ],
                    "correct_answer": "let",
                    "points": 10.0,
                    "explanation": "In Swift, 'let' is used to declare constants, while 'var' is used for variables."
                },
                {
                    "question_id": str(ObjectId()),
                    "question_text": "Swift is type-safe language.",
                    "question_type": "true_false",
                    "options": ["True", "False"],
                    "correct_answer": "True",
                    "points": 10.0,
                    "explanation": "Swift is a type-safe language, which means it performs type checks during compilation."
                }
            ],
            "created_at": datetime.utcnow() - timedelta(days=35),
            "updated_at": datetime.utcnow() - timedelta(days=35)
        }
    ]
    
    await db.quizzes.insert_many(quizzes)
    return quizzes


async def seed_enrollments(db, users, courses, lessons):
    """Seed enrollments"""
    students = [u for u in users if u["role"] == "student"]
    enrollments = []
    
    # Get lessons by course for progress tracking
    course_lessons = {}
    for lesson in lessons:
        course_id = lesson["course_id"]
        if course_id not in course_lessons:
            course_lessons[course_id] = []
        course_lessons[course_id].append(lesson)
    
    # Student 1 (Alice) - Enrolled in Web Dev and Data Science
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[0]["_id"],
        "course_id": courses[0]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=70),
        "status": "active",
        "progress_percentage": 60.0,
        "completed_lessons": [course_lessons[courses[0]["_id"]][i]["_id"] for i in range(3)],
        "last_accessed": datetime.utcnow() - timedelta(days=1)
    })
    
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[0]["_id"],
        "course_id": courses[1]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=50),
        "status": "active",
        "progress_percentage": 25.0,
        "completed_lessons": [course_lessons[courses[1]["_id"]][0]["_id"]],
        "last_accessed": datetime.utcnow() - timedelta(days=3)
    })
    
    # Student 2 (Bob) - Enrolled in Data Science and Advanced Python
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[1]["_id"],
        "course_id": courses[1]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=55),
        "status": "active",
        "progress_percentage": 75.0,
        "completed_lessons": [course_lessons[courses[1]["_id"]][i]["_id"] for i in range(3)],
        "last_accessed": datetime.utcnow() - timedelta(hours=12)
    })
    
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[1]["_id"],
        "course_id": courses[3]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=20),
        "status": "active",
        "progress_percentage": 50.0,
        "completed_lessons": [course_lessons[courses[3]["_id"]][0]["_id"]],
        "last_accessed": datetime.utcnow() - timedelta(days=2)
    })
    
    # Student 3 (Carol) - Enrolled in iOS Development
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[2]["_id"],
        "course_id": courses[2]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=35),
        "status": "active",
        "progress_percentage": 66.67,
        "completed_lessons": [course_lessons[courses[2]["_id"]][i]["_id"] for i in range(2)],
        "last_accessed": datetime.utcnow() - timedelta(hours=6)
    })
    
    # Student 4 (David) - Enrolled in Web Dev
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[3]["_id"],
        "course_id": courses[0]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=65),
        "status": "active",
        "progress_percentage": 40.0,
        "completed_lessons": [course_lessons[courses[0]["_id"]][i]["_id"] for i in range(2)],
        "last_accessed": datetime.utcnow() - timedelta(days=5)
    })
    
    # Student 5 (Emily) - Enrolled in Web Dev and iOS
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[4]["_id"],
        "course_id": courses[0]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=60),
        "status": "active",
        "progress_percentage": 80.0,
        "completed_lessons": [course_lessons[courses[0]["_id"]][i]["_id"] for i in range(4)],
        "last_accessed": datetime.utcnow() - timedelta(hours=2)
    })
    
    enrollments.append({
        "_id": ObjectId(),
        "user_id": students[4]["_id"],
        "course_id": courses[2]["_id"],
        "enrolled_at": datetime.utcnow() - timedelta(days=30),
        "status": "active",
        "progress_percentage": 33.33,
        "completed_lessons": [course_lessons[courses[2]["_id"]][0]["_id"]],
        "last_accessed": datetime.utcnow() - timedelta(days=4)
    })
    
    await db.enrollments.insert_many(enrollments)
    return enrollments


async def seed_discussions(db, users, courses):
    """Seed discussion posts"""
    students = [u for u in users if u["role"] == "student"]
    instructors = [u for u in users if u["role"] == "instructor"]
    
    discussions = [
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "user_id": students[0]["_id"],
            "title": "Best practices for responsive design?",
            "content": "I'm working on my portfolio project and wondering what are the current best practices for responsive web design. Should I use CSS Grid, Flexbox, or both?",
            "tags": ["css", "responsive", "best-practices"],
            "is_pinned": False,
            "is_resolved": True,
            "upvotes": 5,
            "created_at": datetime.utcnow() - timedelta(days=10),
            "updated_at": datetime.utcnow() - timedelta(days=9)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "user_id": instructors[0]["_id"],
            "title": "Week 3 Assignment Tips",
            "content": "Here are some tips for the JavaScript Calculator project: 1) Start with the HTML structure, 2) Style it before adding functionality, 3) Test each operation individually. Feel free to ask questions!",
            "tags": ["assignment", "tips", "javascript"],
            "is_pinned": True,
            "is_resolved": False,
            "upvotes": 12,
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow() - timedelta(days=5)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[0]["_id"],
            "user_id": students[3]["_id"],
            "title": "Confused about async/await",
            "content": "Can someone explain when to use async/await vs promises? I keep getting errors in my code.",
            "tags": ["javascript", "async", "help"],
            "is_pinned": False,
            "is_resolved": False,
            "upvotes": 3,
            "created_at": datetime.utcnow() - timedelta(days=2),
            "updated_at": datetime.utcnow() - timedelta(days=2)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "user_id": students[1]["_id"],
            "title": "Recommended datasets for practice?",
            "content": "Looking for interesting datasets to practice data analysis. Any recommendations besides Kaggle?",
            "tags": ["datasets", "practice", "resources"],
            "is_pinned": False,
            "is_resolved": True,
            "upvotes": 8,
            "created_at": datetime.utcnow() - timedelta(days=15),
            "updated_at": datetime.utcnow() - timedelta(days=14)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[1]["_id"],
            "user_id": instructors[1]["_id"],
            "title": "Additional Resources for Machine Learning",
            "content": "I've compiled a list of additional resources for those interested in diving deeper into machine learning: [links would go here]",
            "tags": ["resources", "machine-learning"],
            "is_pinned": True,
            "is_resolved": False,
            "upvotes": 15,
            "created_at": datetime.utcnow() - timedelta(days=20),
            "updated_at": datetime.utcnow() - timedelta(days=20)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "user_id": students[2]["_id"],
            "title": "SwiftUI vs UIKit",
            "content": "Should I learn UIKit or just focus on SwiftUI for new projects?",
            "tags": ["swiftui", "uikit", "advice"],
            "is_pinned": False,
            "is_resolved": True,
            "upvotes": 6,
            "created_at": datetime.utcnow() - timedelta(days=8),
            "updated_at": datetime.utcnow() - timedelta(days=7)
        },
        {
            "_id": ObjectId(),
            "course_id": courses[2]["_id"],
            "user_id": students[4]["_id"],
            "title": "API key security in iOS apps",
            "content": "What's the best way to store API keys securely in an iOS app? I don't want to expose them in my code.",
            "tags": ["security", "api", "ios"],
            "is_pinned": False,
            "is_resolved": False,
            "upvotes": 4,
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow() - timedelta(days=3)
        }
    ]
    
    await db.discussions.insert_many(discussions)
    return discussions


if __name__ == "__main__":
    asyncio.run(seed_database())

