# =============================================================================
# UNIVERSITY COURSE REGISTRATION SYSTEM
# MongoDB & Big Data - Academic Project
# =============================================================================
# Author: Gharsallah Islem
# Course: Atelier Base de Donnees Avancees
# Instructor: Dr. Ghlela Riadh
# Academic Year: 2024/2025
# =============================================================================
import os
import sys

# Fix encoding for Windows Code Runner (must be before any prints)
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError:
        pass 

from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import OperationFailure, DuplicateKeyError
from bson import ObjectId
import datetime
import certifi
from pprint import pprint

# =============================================================================
# SECTION 1: DATABASE CONNECTION & INITIALIZATION
# =============================================================================

def get_database_connection():
    """
    Establishes connection to MongoDB Atlas cluster.
    Uses TLS/SSL certificates for secure connection.
    Design Decision: Centralized connection management for reusability.
    """
    uri = "mongodb+srv://edu_user:vs0SaIUOy3Cn5YCI@myatlasclusteredu.mv4pxsk.mongodb.net/?retryWrites=true&w=majority"
    
    try:
        # Attempt connection with proper TLS settings
        client = MongoClient(
            uri,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000
        )
        # Test connection
        client.admin.command('ping')
        print("✅ Successfully connected to MongoDB Atlas")
        return client
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\n⚠️  Troubleshooting tips:")
        print("   1. Check your internet connection")
        print("   2. Verify your IP is whitelisted in MongoDB Atlas")
        print("      Visit: https://cloud.mongodb.com/ → Network Access")
        print("   3. Ensure the MongoDB Atlas cluster is active (not paused)")
        print("   4. Try: pip install --upgrade certifi pymongo")
        return None


def initialize_database(client):
    """
    Resets database and creates collections with schema validation.
    Design Decision: Fresh start ensures consistent demo environment.
    Schema validation enforces data integrity at database level.
    """
    db_name = 'university_registration_db'
    
    # Drop existing database for clean slate
    print(f"\n🔄 Resetting database '{db_name}'...")
    client.drop_database(db_name)
    print("✅ Database dropped successfully")
    
    db = client[db_name]
    print(f"✅ Connected to '{db_name}'\n")
    
    return db


# =============================================================================
# SECTION 2: COLLECTION CREATION WITH VALIDATION
# =============================================================================

def create_collections(db):
    """
    Creates all collections with $jsonSchema validation.
    Validation ensures:
    - Data type correctness
    - Required fields presence
    - Business rule enforcement
    - Data quality at insertion time
    """
    
    print("📦 Creating collections with validation...")
    
    # ------------------------------------
    # STUDENTS COLLECTION
    # ------------------------------------
    # Data Model: Embedded contact information
    # Relationship: Referenced in enrollments (one-to-many)
    
    db.create_collection("students", validator={
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["registration_number", "full_name", "email", "date_of_birth", "major", "enrollment_year"],
            "properties": {
                "registration_number": {
                    "bsonType": "string",
                    "description": "Unique student ID - required"
                },
                "full_name": {
                    "bsonType": "string",
                    "description": "Student full name - required"
                },
                "email": {
                    "bsonType": "string",
                    "pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                    "description": "Valid email address - required"
                },
                "date_of_birth": {
                    "bsonType": "date",
                    "description": "Birth date - required"
                },
                "major": {
                    "bsonType": "string",
                    "description": "Field of study - required"
                },
                "enrollment_year": {
                    "bsonType": "int",
                    "minimum": 2000,
                    "maximum": 2030,
                    "description": "Year student enrolled - required"
                },
                "contact": {
                    "bsonType": "object",
                    "description": "Embedded contact information",
                    "properties": {
                        "phone": {"bsonType": "string"},
                        "address": {"bsonType": "string"},
                        "city": {"bsonType": "string"},
                        "country": {"bsonType": "string"}
                    }
                },
                "is_active": {
                    "bsonType": "bool",
                    "description": "Soft delete flag"
                }
            }
        }
    })
    
    # Unique index on registration number (business rule: no duplicate students)
    db.students.create_index("registration_number", unique=True)
    # Performance index for searches by email
    db.students.create_index("email")
    # Compound index for filtering active students by major
    db.students.create_index([("is_active", ASCENDING), ("major", ASCENDING)])
    
    print("  ✅ students collection created")
    
    # ------------------------------------
    # INSTRUCTORS COLLECTION
    # ------------------------------------
    # Data Model: Embedded profile details
    # Relationship: Referenced in courses (one-to-many)
    
    db.create_collection("instructors", validator={
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["instructor_id", "full_name", "email", "department", "hire_date"],
            "properties": {
                "instructor_id": {
                    "bsonType": "string",
                    "description": "Unique instructor identifier - required"
                },
                "full_name": {
                    "bsonType": "string",
                    "description": "Instructor full name - required"
                },
                "email": {
                    "bsonType": "string",
                    "pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                    "description": "Valid email - required"
                },
                "department": {
                    "bsonType": "string",
                    "description": "Academic department - required"
                },
                "hire_date": {
                    "bsonType": "date",
                    "description": "Date hired - required"
                },
                "rank": {
                    "enum": ["Assistant Professor", "Associate Professor", "Full Professor", "Lecturer"],
                    "description": "Academic rank"
                },
                "profile": {
                    "bsonType": "object",
                    "description": "Embedded profile details",
                    "properties": {
                        "office": {"bsonType": "string"},
                        "phone": {"bsonType": "string"},
                        "specialization": {"bsonType": "array", "items": {"bsonType": "string"}},
                        "bio": {"bsonType": "string"}
                    }
                },
                "is_active": {
                    "bsonType": "bool",
                    "description": "Soft delete flag"
                }
            }
        }
    })
    
    db.instructors.create_index("instructor_id", unique=True)
    db.instructors.create_index("department")
    db.instructors.create_index([("is_active", ASCENDING), ("department", ASCENDING)])
    
    print("  ✅ instructors collection created")
    
    # ------------------------------------
    # COURSES COLLECTION
    # ------------------------------------
    # Data Model: Embedded schedule and credits information
    # Relationship: References instructor_id (many-to-one)
    
    db.create_collection("courses", validator={
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["course_code", "course_name", "credits", "department", "semester"],
            "properties": {
                "course_code": {
                    "bsonType": "string",
                    "description": "Unique course identifier - required"
                },
                "course_name": {
                    "bsonType": "string",
                    "description": "Course title - required"
                },
                "credits": {
                    "bsonType": "int",
                    "minimum": 1,
                    "maximum": 6,
                    "description": "Credit hours (1-6) - required"
                },
                "department": {
                    "bsonType": "string",
                    "description": "Offering department - required"
                },
                "semester": {
                    "bsonType": "string",
                    "enum": ["Fall 2024", "Spring 2025", "Summer 2025", "Fall 2025"],
                    "description": "Current semester - required"
                },
                "instructor_id": {
                    "bsonType": "objectId",
                    "description": "Reference to instructor (foreign key)"
                },
                "schedule": {
                    "bsonType": "object",
                    "description": "Embedded schedule information",
                    "properties": {
                        "days": {"bsonType": "array", "items": {"bsonType": "string"}},
                        "time": {"bsonType": "string"},
                        "room": {"bsonType": "string"}
                    }
                },
                "max_capacity": {
                    "bsonType": "int",
                    "minimum": 10,
                    "maximum": 200,
                    "description": "Maximum students allowed"
                },
                "prerequisites": {
                    "bsonType": "array",
                    "items": {"bsonType": "string"},
                    "description": "List of prerequisite course codes"
                },
                "is_active": {
                    "bsonType": "bool",
                    "description": "Soft delete flag"
                }
            }
        }
    })
    
    db.courses.create_index("course_code", unique=True)
    db.courses.create_index("department")
    db.courses.create_index("semester")
    db.courses.create_index("instructor_id")
    # Text index for full-text search on course names
    db.courses.create_index([("course_name", TEXT), ("course_code", TEXT)])
    
    print("  ✅ courses collection created")
    
    # ------------------------------------
    # ENROLLMENTS COLLECTION
    # ------------------------------------
    # Data Model: Pure reference model (linking table)
    # Relationship: References student_id and course_id (many-to-many)
    
    db.create_collection("enrollments", validator={
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["student_id", "course_id", "enrollment_date", "status"],
            "properties": {
                "student_id": {
                    "bsonType": "objectId",
                    "description": "Reference to student - required"
                },
                "course_id": {
                    "bsonType": "objectId",
                    "description": "Reference to course - required"
                },
                "enrollment_date": {
                    "bsonType": "date",
                    "description": "Date enrolled - required"
                },
                "status": {
                    "enum": ["Enrolled", "Completed", "Dropped", "Withdrawn"],
                    "description": "Enrollment status - required"
                },
                "grade": {
                    "bsonType": "string",
                    "enum": ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F", "W", "I", "P"],
                    "description": "Final grade (optional)"
                },
                "midterm_grade": {
                    "bsonType": "double",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Midterm score (0-100)"
                },
                "final_grade": {
                    "bsonType": "double",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Final exam score (0-100)"
                }
            }
        }
    })
    
    # Compound index for efficient enrollment queries
    db.enrollments.create_index([("student_id", ASCENDING), ("course_id", ASCENDING)], unique=True)
    db.enrollments.create_index("course_id")
    db.enrollments.create_index("status")
    # Compound index for active enrollments per student
    db.enrollments.create_index([("student_id", ASCENDING), ("status", ASCENDING)])
    
    print("  ✅ enrollments collection created")
    print("\n✅ All collections created with validation and indexes\n")


# =============================================================================
# SECTION 3: SEED DATA - REALISTIC DATASET
# =============================================================================

def seed_database(db):
    """
    Populates database with realistic academic data.
    Design Decision: 
    - Creates foundational data for demonstration
    - Uses realistic scenarios and relationships
    - Includes varied data for comprehensive queries
    """
    
    print("🌱 Seeding database with initial data...\n")
    
    # ------------------------------------
    # SEED STUDENTS
    # ------------------------------------
    
    students_data = [
        {
            "registration_number": "STU2024000",
            "full_name": "Gharsallah Islem",
            "email": "gharsallah.islem@university.edu",
            "date_of_birth": datetime.datetime(2002, 5, 20),
            "major": "Computer Science",
            "enrollment_year": 2024,
            "contact": {
                "phone": "+216-XX-XXX-000",
                "address": "Student Residence",
                "city": "Tunis",
                "country": "Tunisia"
            },
            "is_active": True
        },
        {
            "registration_number": "STU2024001",
            "full_name": "Ahmed Hassan",
            "email": "ahmed.hassan@university.edu",
            "date_of_birth": datetime.datetime(2003, 3, 15),
            "major": "Computer Science",
            "enrollment_year": 2024,
            "contact": {
                "phone": "+216-98-765-432",
                "address": "123 University Avenue",
                "city": "Tunis",
                "country": "Tunisia"
            },
            "is_active": True
        },
        {
            "registration_number": "STU2024002",
            "full_name": "Fatima Zahra",
            "email": "fatima.zahra@university.edu",
            "date_of_birth": datetime.datetime(2002, 7, 22),
            "major": "Computer Science",
            "enrollment_year": 2023,
            "contact": {
                "phone": "+216-97-654-321",
                "address": "456 Campus Road",
                "city": "Tunis",
                "country": "Tunisia"
            },
            "is_active": True
        },
        {
            "registration_number": "STU2024003",
            "full_name": "Mohamed Ali",
            "email": "mohamed.ali@university.edu",
            "date_of_birth": datetime.datetime(2003, 11, 8),
            "major": "Business Administration",
            "enrollment_year": 2024,
            "contact": {
                "phone": "+216-96-543-210",
                "address": "789 College Street",
                "city": "Sfax",
                "country": "Tunisia"
            },
            "is_active": True
        },
        {
            "registration_number": "STU2024004",
            "full_name": "Leila Ben Said",
            "email": "leila.bensaid@university.edu",
            "date_of_birth": datetime.datetime(2002, 5, 30),
            "major": "Data Science",
            "enrollment_year": 2023,
            "contact": {
                "phone": "+216-95-432-109",
                "address": "321 Academic Lane",
                "city": "Sousse",
                "country": "Tunisia"
            },
            "is_active": True
        },
        {
            "registration_number": "STU2024005",
            "full_name": "Youssef Trabelsi",
            "email": "youssef.trabelsi@university.edu",
            "date_of_birth": datetime.datetime(2004, 1, 12),
            "major": "Computer Science",
            "enrollment_year": 2024,
            "contact": {
                "phone": "+216-94-321-098",
                "address": "654 Student Plaza",
                "city": "Tunis",
                "country": "Tunisia"
            },
            "is_active": True
        },
        {
            "registration_number": "STU2023001",
            "full_name": "Amira Khelifi",
            "email": "amira.khelifi@university.edu",
            "date_of_birth": datetime.datetime(2001, 9, 18),
            "major": "Data Science",
            "enrollment_year": 2022,
            "contact": {
                "phone": "+216-93-210-987",
                "address": "987 Scholar Drive",
                "city": "Monastir",
                "country": "Tunisia"
            },
            "is_active": True
        }
    ]
    
    result = db.students.insert_many(students_data)
    print(f"  ✅ Inserted {len(result.inserted_ids)} students")
    
    # ------------------------------------
    # SEED INSTRUCTORS
    # ------------------------------------
    
    instructors_data = [
        {
            "instructor_id": "INST000",
            "full_name": "Dr. Ghlela Riadh",
            "email": "ghlela.riadh@university.edu",
            "department": "Computer Science",
            "hire_date": datetime.datetime(2010, 9, 1),
            "rank": "Full Professor",
            "profile": {
                "office": "CS Building, Room 100",
                "phone": "+216-71-000-001",
                "specialization": ["MongoDB", "Big Data", "Advanced Databases", "NoSQL Systems"],
                "bio": "Course instructor specializing in advanced database systems and big data technologies"
            },
            "is_active": True
        },
        {
            "instructor_id": "INST001",
            "full_name": "Dr. Karim Mansour",
            "email": "karim.mansour@university.edu",
            "department": "Computer Science",
            "hire_date": datetime.datetime(2015, 9, 1),
            "rank": "Associate Professor",
            "profile": {
                "office": "CS Building, Room 301",
                "phone": "+216-71-123-456",
                "specialization": ["Databases", "Big Data", "Cloud Computing"],
                "bio": "Expert in database systems and distributed computing"
            },
            "is_active": True
        },
        {
            "instructor_id": "INST002",
            "full_name": "Prof. Samia Gharbi",
            "email": "samia.gharbi@university.edu",
            "department": "Computer Science",
            "hire_date": datetime.datetime(2010, 9, 1),
            "rank": "Full Professor",
            "profile": {
                "office": "CS Building, Room 305",
                "phone": "+216-71-123-457",
                "specialization": ["Machine Learning", "Artificial Intelligence", "Data Science"],
                "bio": "Leading researcher in AI and machine learning applications"
            },
            "is_active": True
        },
        {
            "instructor_id": "INST003",
            "full_name": "Dr. Mehdi Jlassi",
            "email": "mehdi.jlassi@university.edu",
            "department": "Business Administration",
            "hire_date": datetime.datetime(2018, 9, 1),
            "rank": "Assistant Professor",
            "profile": {
                "office": "Business Building, Room 201",
                "phone": "+216-71-123-458",
                "specialization": ["Business Analytics", "Strategic Management", "Entrepreneurship"],
                "bio": "Specializes in business strategy and analytics"
            },
            "is_active": True
        },
        {
            "instructor_id": "INST004",
            "full_name": "Dr. Nadia Ferchichi",
            "email": "nadia.ferchichi@university.edu",
            "department": "Computer Science",
            "hire_date": datetime.datetime(2020, 9, 1),
            "rank": "Lecturer",
            "profile": {
                "office": "CS Building, Room 210",
                "phone": "+216-71-123-459",
                "specialization": ["Web Development", "Software Engineering", "Mobile Apps"],
                "bio": "Industry expert in software development and agile methodologies"
            },
            "is_active": True
        }
    ]
    
    result = db.instructors.insert_many(instructors_data)
    instructor_ids = result.inserted_ids
    print(f"  ✅ Inserted {len(instructor_ids)} instructors")
    
    # ------------------------------------
    # SEED COURSES
    # ------------------------------------
    
    courses_data = [
        {
            "course_code": "CS301",
            "course_name": "Database Systems",
            "credits": 3,
            "department": "Computer Science",
            "semester": "Fall 2024",
            "instructor_id": instructor_ids[0],  # Dr. Karim Mansour
            "schedule": {
                "days": ["Monday", "Wednesday"],
                "time": "10:00 AM - 11:30 AM",
                "room": "CS-101"
            },
            "max_capacity": 40,
            "prerequisites": ["CS201"],
            "is_active": True
        },
        {
            "course_code": "CS401",
            "course_name": "Big Data Analytics",
            "credits": 4,
            "department": "Computer Science",
            "semester": "Fall 2024",
            "instructor_id": instructor_ids[0],  # Dr. Karim Mansour
            "schedule": {
                "days": ["Tuesday", "Thursday"],
                "time": "2:00 PM - 4:00 PM",
                "room": "CS-102"
            },
            "max_capacity": 35,
            "prerequisites": ["CS301"],
            "is_active": True
        },
        {
            "course_code": "CS501",
            "course_name": "Machine Learning",
            "credits": 4,
            "department": "Computer Science",
            "semester": "Fall 2024",
            "instructor_id": instructor_ids[1],  # Prof. Samia Gharbi
            "schedule": {
                "days": ["Monday", "Wednesday", "Friday"],
                "time": "9:00 AM - 10:30 AM",
                "room": "CS-201"
            },
            "max_capacity": 30,
            "prerequisites": ["CS301", "MATH201"],
            "is_active": True
        },
        {
            "course_code": "DS301",
            "course_name": "Data Mining",
            "credits": 3,
            "department": "Computer Science",
            "semester": "Spring 2025",
            "instructor_id": instructor_ids[1],  # Prof. Samia Gharbi
            "schedule": {
                "days": ["Tuesday", "Thursday"],
                "time": "11:00 AM - 12:30 PM",
                "room": "CS-103"
            },
            "max_capacity": 35,
            "prerequisites": ["CS201"],
            "is_active": True
        },
        {
            "course_code": "BUS201",
            "course_name": "Business Analytics",
            "credits": 3,
            "department": "Business Administration",
            "semester": "Fall 2024",
            "instructor_id": instructor_ids[2],  # Dr. Mehdi Jlassi
            "schedule": {
                "days": ["Monday", "Wednesday"],
                "time": "1:00 PM - 2:30 PM",
                "room": "BUS-101"
            },
            "max_capacity": 50,
            "prerequisites": [],
            "is_active": True
        },
        {
            "course_code": "CS201",
            "course_name": "Web Development",
            "credits": 3,
            "department": "Computer Science",
            "semester": "Fall 2024",
            "instructor_id": instructor_ids[3],  # Dr. Nadia Ferchichi
            "schedule": {
                "days": ["Tuesday", "Thursday"],
                "time": "3:00 PM - 4:30 PM",
                "room": "CS-Lab1"
            },
            "max_capacity": 25,
            "prerequisites": [],
            "is_active": True
        }
    ]
    
    result = db.courses.insert_many(courses_data)
    course_ids = result.inserted_ids
    print(f"  ✅ Inserted {len(course_ids)} courses")
    
    # ------------------------------------
    # SEED ENROLLMENTS
    # ------------------------------------
    # Create realistic enrollment scenarios
    
    enrollments_data = [
        # Ahmed Hassan (STU2024001) - Computer Science sophomore
        {
            "student_id": db.students.find_one({"registration_number": "STU2024001"})["_id"],
            "course_id": course_ids[0],  # CS301 Database Systems
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 85.5
        },
        {
            "student_id": db.students.find_one({"registration_number": "STU2024001"})["_id"],
            "course_id": course_ids[5],  # CS201 Web Development
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 92.0
        },
        
        # Fatima Zahra (STU2024002) - Computer Science junior
        {
            "student_id": db.students.find_one({"registration_number": "STU2024002"})["_id"],
            "course_id": course_ids[0],  # CS301 Database Systems
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 88.0,
            "final_grade": 90.5,
            "grade": "A-"
        },
        {
            "student_id": db.students.find_one({"registration_number": "STU2024002"})["_id"],
            "course_id": course_ids[1],  # CS401 Big Data Analytics
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 91.0
        },
        {
            "student_id": db.students.find_one({"registration_number": "STU2024002"})["_id"],
            "course_id": course_ids[2],  # CS501 Machine Learning
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 87.5
        },
        
        # Mohamed Ali (STU2024003) - Business Administration
        {
            "student_id": db.students.find_one({"registration_number": "STU2024003"})["_id"],
            "course_id": course_ids[4],  # BUS201 Business Analytics
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 78.0
        },
        
        # Leila Ben Said (STU2024004) - Data Science junior
        {
            "student_id": db.students.find_one({"registration_number": "STU2024004"})["_id"],
            "course_id": course_ids[1],  # CS401 Big Data Analytics
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 95.0
        },
        {
            "student_id": db.students.find_one({"registration_number": "STU2024004"})["_id"],
            "course_id": course_ids[2],  # CS501 Machine Learning
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 93.5
        },
        
        # Youssef Trabelsi (STU2024005) - Computer Science freshman
        {
            "student_id": db.students.find_one({"registration_number": "STU2024005"})["_id"],
            "course_id": course_ids[5],  # CS201 Web Development
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 82.0
        },
        
        # Amira Khelifi (STU2023001) - Data Science senior - completed courses
        {
            "student_id": db.students.find_one({"registration_number": "STU2023001"})["_id"],
            "course_id": course_ids[0],  # CS301 Database Systems
            "enrollment_date": datetime.datetime(2023, 9, 1),
            "status": "Completed",
            "midterm_grade": 90.0,
            "final_grade": 92.0,
            "grade": "A"
        },
        {
            "student_id": db.students.find_one({"registration_number": "STU2023001"})["_id"],
            "course_id": course_ids[2],  # CS501 Machine Learning
            "enrollment_date": datetime.datetime(2024, 9, 1),
            "status": "Enrolled",
            "midterm_grade": 94.0
        }
    ]
    
    result = db.enrollments.insert_many(enrollments_data)
    print(f"  ✅ Inserted {len(result.inserted_ids)} enrollments")
    
    print("\n✅ Database seeded successfully!\n")


# =============================================================================
# SECTION 4: DEMONSTRATION OF MONGODB CONCEPTS
# =============================================================================

def demonstrate_crud_operations(db):
    """
    Demonstrates all CRUD operations with examples.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: CRUD OPERATIONS")
    print("="*70)
    
    # CREATE - insertOne
    print("\n1️⃣ CREATE (insertOne)")
    print("-" * 70)
    new_student = {
        "registration_number": "STU2025001",
        "full_name": "Sara Belkadi",
        "email": "sara.belkadi@university.edu",
        "date_of_birth": datetime.datetime(2004, 6, 15),
        "major": "Data Science",
        "enrollment_year": 2025,
        "contact": {
            "phone": "+216-91-111-222",
            "address": "100 New Street",
            "city": "Tunis",
            "country": "Tunisia"
        },
        "is_active": True
    }
    result = db.students.insert_one(new_student)
    print(f"✅ Inserted student with ID: {result.inserted_id}")
    
    # READ - find with filters
    print("\n2️⃣ READ (find with filters)")
    print("-" * 70)
    print("Computer Science students:")
    cs_students = db.students.find(
        {"major": "Computer Science", "is_active": True},
        {"registration_number": 1, "full_name": 1, "enrollment_year": 1, "_id": 0}
    ).limit(3)
    for student in cs_students:
        print(f"  • {student['registration_number']}: {student['full_name']} (Year: {student['enrollment_year']})")
    
    # UPDATE - updateOne
    print("\n3️⃣ UPDATE (updateOne with $set)")
    print("-" * 70)
    result = db.students.update_one(
        {"registration_number": "STU2025001"},
        {"$set": {"contact.phone": "+216-91-999-888"}}
    )
    print(f"✅ Updated {result.modified_count} document(s)")
    
    # DELETE - Soft delete (updateOne with is_active flag)
    print("\n4️⃣ DELETE (Soft delete)")
    print("-" * 70)
    result = db.students.update_one(
        {"registration_number": "STU2025001"},
        {"$set": {"is_active": False}}
    )
    print(f"✅ Soft deleted {result.modified_count} document(s)")
    
    print("\n" + "="*70)


def demonstrate_advanced_queries(db):
    """
    Demonstrates advanced query operators and techniques.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: ADVANCED QUERIES")
    print("="*70)
    
    # Query with comparison operators
    print("\n1️⃣ Comparison Operators ($gt, $gte, $lt, $lte)")
    print("-" * 70)
    high_performers = db.enrollments.find(
        {"midterm_grade": {"$gte": 90}, "status": "Enrolled"},
        {"_id": 0, "midterm_grade": 1}
    ).limit(3)
    print("Students with midterm grade >= 90:")
    for enr in high_performers:
        print(f"  • Grade: {enr.get('midterm_grade', 'N/A')}")
    
    # Query with $in operator
    print("\n2️⃣ $in Operator")
    print("-" * 70)
    stem_students = db.students.find(
        {"major": {"$in": ["Computer Science", "Data Science"]}, "is_active": True},
        {"_id": 0, "full_name": 1, "major": 1}
    ).limit(3)
    print("STEM students (CS or Data Science):")
    for student in stem_students:
        print(f"  • {student['full_name']} - {student['major']}")
    
    # Query with $regex for pattern matching
    print("\n3️⃣ $regex for Pattern Matching")
    print("-" * 70)
    courses_with_data = db.courses.find(
        {"course_name": {"$regex": "Data", "$options": "i"}, "is_active": True},
        {"_id": 0, "course_code": 1, "course_name": 1}
    )
    print("Courses with 'Data' in name:")
    for course in courses_with_data:
        print(f"  • {course['course_code']}: {course['course_name']}")
    
    # Projection
    print("\n4️⃣ Projection (selecting specific fields)")
    print("-" * 70)
    instructors = db.instructors.find(
        {"department": "Computer Science", "is_active": True},
        {"full_name": 1, "rank": 1, "profile.specialization": 1, "_id": 0}
    ).limit(2)
    print("CS Department instructors (limited fields):")
    for inst in instructors:
        specs = inst.get('profile', {}).get('specialization', [])
        print(f"  • {inst['full_name']} ({inst.get('rank', 'N/A')})")
        print(f"    Specializations: {', '.join(specs)}")
    
    print("\n" + "="*70)


def demonstrate_aggregation_framework(db):
    """
    Demonstrates MongoDB aggregation pipeline with multiple stages.
    This is crucial for Big Data analytics.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: AGGREGATION FRAMEWORK")
    print("="*70)
    
    # Aggregation 1: $group and $sort
    print("\n1️⃣ Students by Major ($group, $sort)")
    print("-" * 70)
    pipeline = [
        {"$match": {"is_active": True}},
        {"$group": {
            "_id": "$major",
            "count": {"$sum": 1},
            "avg_year": {"$avg": "$enrollment_year"}
        }},
        {"$sort": {"count": -1}},
        {"$project": {
            "major": "$_id",
            "student_count": "$count",
            "avg_enrollment_year": {"$round": ["$avg_year", 0]},
            "_id": 0
        }}
    ]
    results = list(db.students.aggregate(pipeline))
    for result in results:
        print(f"  • {result['major']}: {result['student_count']} students (Avg year: {int(result['avg_enrollment_year'])})")
    
    # Aggregation 2: $lookup (JOIN operation)
    print("\n2️⃣ Course Enrollment with $lookup (JOIN)")
    print("-" * 70)
    pipeline = [
        {"$match": {"course_code": "CS301"}},
        {"$lookup": {
            "from": "enrollments",
            "localField": "_id",
            "foreignField": "course_id",
            "as": "enrollments"
        }},
        {"$project": {
            "_id": 0,
            "course_code": 1,
            "course_name": 1,
            "max_capacity": 1,
            "enrolled_count": {"$size": "$enrollments"}
        }}
    ]
    results = list(db.courses.aggregate(pipeline))
    for result in results:
        print(f"  • {result['course_code']}: {result['course_name']}")
        print(f"    Enrolled: {result['enrolled_count']}/{result['max_capacity']}")
    
    # Aggregation 3: Complex pipeline with $unwind
    print("\n3️⃣ Instructor Workload ($lookup, $group, $unwind)")
    print("-" * 70)
    pipeline = [
        {"$match": {"is_active": True, "semester": "Fall 2024"}},
        {"$lookup": {
            "from": "instructors",
            "localField": "instructor_id",
            "foreignField": "_id",
            "as": "instructor_info"
        }},
        {"$unwind": {"path": "$instructor_info", "preserveNullAndEmptyArrays": True}},
        {"$group": {
            "_id": "$instructor_id",
            "instructor_name": {"$first": "$instructor_info.full_name"},
            "total_courses": {"$sum": 1},
            "total_credits": {"$sum": "$credits"}
        }},
        {"$sort": {"total_credits": -1}}
    ]
    results = list(db.courses.aggregate(pipeline))
    print("Fall 2024 Teaching Load:")
    for inst in results:
        print(f"  • {inst.get('instructor_name', 'Unassigned')}: {inst['total_courses']} courses ({inst['total_credits']} credits)")
    
    # Aggregation 4: $facet for multiple aggregations
    print("\n4️⃣ Multiple Aggregations with $facet")
    print("-" * 70)
    pipeline = [
        {"$match": {"status": "Enrolled"}},
        {"$facet": {
            "total_stats": [
                {"$group": {
                    "_id": None,
                    "total_enrollments": {"$sum": 1},
                    "avg_midterm": {"$avg": "$midterm_grade"}
                }}
            ],
            "by_status": [
                {"$group": {
                    "_id": "$status",
                    "count": {"$sum": 1}
                }}
            ]
        }}
    ]
    results = list(db.enrollments.aggregate(pipeline))
    if results and results[0]['total_stats']:
        stats = results[0]['total_stats'][0]
        print(f"  • Total Active Enrollments: {stats['total_enrollments']}")
        print(f"  • Average Midterm Grade: {stats.get('avg_midterm', 0):.2f}")
    
    print("\n" + "="*70)


def demonstrate_indexing(db):
    """
    Demonstrates indexing strategies and their impact.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: INDEXING STRATEGIES")
    print("="*70)
    
    # Show existing indexes
    print("\n1️⃣ Existing Indexes")
    print("-" * 70)
    
    collections_to_check = ["students", "instructors", "courses", "enrollments"]
    for coll_name in collections_to_check:
        print(f"\n{coll_name.upper()} collection indexes:")
        indexes = db[coll_name].list_indexes()
        for idx in indexes:
            index_keys = list(idx['key'].keys())
            print(f"  • {idx['name']}: {', '.join(index_keys)}")
            if 'unique' in idx and idx['unique']:
                print(f"    (Unique constraint)")
    
    print("\n" + "="*70)


def demonstrate_bulk_operations(db):
    """
    Demonstrates bulk operations for efficient data manipulation.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: BULK OPERATIONS")
    print("="*70)
    
    # Bulk update with updateMany
    print("\n1️⃣ Bulk Update with updateMany")
    print("-" * 70)
    result = db.enrollments.update_many(
        {"status": "Enrolled", "midterm_grade": {"$exists": True}},
        {"$inc": {"midterm_grade": 0}}  # Adding 0 just for demo (no actual change)
    )
    print(f"✅ Matched {result.matched_count} document(s) for bulk update")
    
    # Count documents
    print("\n2️⃣ Count Operations")
    print("-" * 70)
    active_students = db.students.count_documents({"is_active": True})
    total_enrollments = db.enrollments.count_documents({"status": "Enrolled"})
    print(f"  • Active Students: {active_students}")
    print(f"  • Current Enrollments: {total_enrollments}")
    
    print("\n" + "="*70)


def demonstrate_text_search(db):
    """
    Demonstrates full-text search capabilities.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: FULL-TEXT SEARCH")
    print("="*70)
    
    print("\n1️⃣ Text Search on Courses")
    print("-" * 70)
    search_term = "Data"
    try:
        results = list(db.courses.find(
            {"$text": {"$search": search_term}, "is_active": True},
            {"score": {"$meta": "textScore"}, "course_code": 1, "course_name": 1}
        ).sort([("score", {"$meta": "textScore"})]).limit(5))
        
        print(f"Search results for '{search_term}':")
        for course in results:
            print(f"  • {course['course_code']}: {course['course_name']}")
            print(f"    Relevance score: {course['score']:.2f}")
    except Exception as e:
        print(f"  Note: Text search requires text index (already created)")
    
    print("\n" + "="*70)


def demonstrate_analytics_reports(db):
    """
    Demonstrates real-world analytics queries for academic reporting.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: ANALYTICS & REPORTING")
    print("="*70)
    
    # Report 1: Top Performing Students
    print("\n1️⃣ Top Performing Students")
    print("-" * 70)
    pipeline = [
        {"$match": {"midterm_grade": {"$exists": True}, "status": {"$in": ["Enrolled", "Completed"]}}},
        {"$group": {
            "_id": "$student_id",
            "avg_grade": {"$avg": "$midterm_grade"},
            "course_count": {"$sum": 1}
        }},
        {"$match": {"course_count": {"$gte": 2}}},
        {"$lookup": {
            "from": "students",
            "localField": "_id",
            "foreignField": "_id",
            "as": "student_info"
        }},
        {"$unwind": "$student_info"},
        {"$project": {
            "full_name": "$student_info.full_name",
            "major": "$student_info.major",
            "avg_grade": {"$round": ["$avg_grade", 2]},
            "course_count": 1,
            "_id": 0
        }},
        {"$sort": {"avg_grade": -1}},
        {"$limit": 5}
    ]
    results = list(db.enrollments.aggregate(pipeline))
    print("Top 5 students by midterm average:")
    for i, student in enumerate(results, 1):
        print(f"  {i}. {student['full_name']} ({student['major']})")
        print(f"     Avg: {student['avg_grade']}, Courses: {student['course_count']}")
    
    # Report 2: Course Fill Rates
    print("\n2️⃣ Course Fill Rates")
    print("-" * 70)
    pipeline = [
        {"$lookup": {
            "from": "enrollments",
            "localField": "_id",
            "foreignField": "course_id",
            "as": "enrollments"
        }},
        {"$match": {"is_active": True, "semester": "Fall 2024"}},
        {"$project": {
            "course_code": 1,
            "course_name": 1,
            "max_capacity": 1,
            "enrolled_count": {
                "$size": {
                    "$filter": {
                        "input": "$enrollments",
                        "as": "enr",
                        "cond": {"$eq": ["$$enr.status", "Enrolled"]}
                    }
                }
            }
        }},
        {"$addFields": {
            "fill_rate": {
                "$multiply": [
                    {"$divide": ["$enrolled_count", "$max_capacity"]},
                    100
                ]
            }
        }},
        {"$sort": {"fill_rate": -1}}
    ]
    results = list(db.courses.aggregate(pipeline))
    print("Fall 2024 course fill rates:")
    for course in results:
        print(f"  • {course['course_code']}: {course['enrolled_count']}/{course['max_capacity']} ({course['fill_rate']:.1f}%)")
    
    print("\n" + "="*70)


def show_database_statistics(db):
    """
    Display overall database statistics.
    """
    print("\n" + "="*70)
    print("DATABASE STATISTICS")
    print("="*70)
    
    stats = {
        "students": db.students.count_documents({"is_active": True}),
        "instructors": db.instructors.count_documents({"is_active": True}),
        "courses": db.courses.count_documents({"is_active": True}),
        "enrollments": db.enrollments.count_documents({"status": "Enrolled"})
    }
    
    print("\nActive Records:")
    print(f"  • Students: {stats['students']}")
    print(f"  • Instructors: {stats['instructors']}")
    print(f"  • Courses: {stats['courses']}")
    print(f"  • Active Enrollments: {stats['enrollments']}")
    
    print("\n" + "="*70)


# =============================================================================
# MAIN EXECUTION WITH INTERACTIVE MENU
# =============================================================================

def display_menu():
    """Display the interactive main menu."""
    print("\n" + "="*70)
    print("🎓 UNIVERSITY COURSE REGISTRATION SYSTEM - MAIN MENU")
    print("="*70)
    print("\n📚 MONGODB DEMONSTRATIONS")
    print("  1.  Demonstrate CRUD Operations")
    print("  2.  Demonstrate Advanced Queries")
    print("  3.  Demonstrate Aggregation Framework")
    print("  4.  Demonstrate Indexing Strategies")
    print("  5.  Demonstrate Bulk Operations")
    print("  6.  Demonstrate Full-Text Search")
    print("  7.  Demonstrate Analytics & Reporting")
    print("  8.  Show Database Statistics")
    
    print("\n🔄 DATABASE MANAGEMENT")
    print("  9.  Reset & Reseed Database")
    print("  10. View All Collections")
    
    print("\n📊 QUICK DEMONSTRATIONS")
    print("  11. Run ALL Demonstrations (Auto-mode)")
    
    print("\n❌ EXIT")
    print("  0.  Exit Application")
    
    print("\n" + "="*70)


def view_all_collections(db):
    """Display summary of all collections."""
    print("\n" + "="*70)
    print("ALL COLLECTIONS SUMMARY")
    print("="*70)
    
    # Students
    print("\n1️⃣ STUDENTS")
    print("-" * 70)
    students = db.students.find({"is_active": True}).limit(5)
    for student in students:
        print(f"  • {student['registration_number']}: {student['full_name']} ({student['major']})")
    total = db.students.count_documents({"is_active": True})
    print(f"  Total: {total} active students")
    
    # Instructors
    print("\n2️⃣ INSTRUCTORS")
    print("-" * 70)
    instructors = db.instructors.find({"is_active": True}).limit(5)
    for instructor in instructors:
        print(f"  • {instructor['instructor_id']}: {instructor['full_name']} ({instructor['department']})")
    total = db.instructors.count_documents({"is_active": True})
    print(f"  Total: {total} active instructors")
    
    # Courses
    print("\n3️⃣ COURSES")
    print("-" * 70)
    courses = db.courses.find({"is_active": True}).limit(5)
    for course in courses:
        print(f"  • {course['course_code']}: {course['course_name']} ({course['credits']} credits)")
    total = db.courses.count_documents({"is_active": True})
    print(f"  Total: {total} active courses")
    
    # Enrollments
    print("\n4️⃣ ENROLLMENTS")
    print("-" * 70)
    total = db.enrollments.count_documents({"status": "Enrolled"})
    print(f"  Total: {total} active enrollments")
    
    print("\n" + "="*70)


def reset_and_reseed(db, client):
    """Reset database and reseed with fresh data."""
    print("\n" + "="*70)
    print("⚠️  RESET DATABASE")
    print("="*70)
    confirm = input("\nThis will DELETE all data and reset the database. Continue? (yes/no): ").strip().lower()
    
    if confirm == "yes":
        print("\n🔄 Resetting database...")
        db = initialize_database(client)
        print("\n📋 Creating collections...")
        create_collections(db)
        print("\n🌱 Seeding database...")
        seed_database(db)
        print("\n✅ Database reset complete!")
        return db
    else:
        print("\n❌ Reset cancelled.")
        return db


def main():
    """
    Main application entry point with interactive menu.
    """
    print("\n" + "="*70)
    print("🎓 UNIVERSITY COURSE REGISTRATION SYSTEM")
    print("   MongoDB & Big Data - Academic Project")
    print("="*70)
    
    # Step 1: Connect to MongoDB
    print("\n📡 Connecting to MongoDB Atlas...")
    print("-" * 70)
    client = get_database_connection()
    
    if not client:
        print("\n❌ Failed to connect to MongoDB. Please check:")
        print("   1. Your internet connection")
        print("   2. MongoDB Atlas IP whitelist settings")
        print("   3. Cluster status (not paused)")
        return
    
    # Step 2: Initialize database
    print("\n🗄️  Initializing Database...")
    print("-" * 70)
    db = initialize_database(client)
    
    # Step 3: Create collections with validation
    print("\n📋 Creating Collections with Validation...")
    print("-" * 70)
    create_collections(db)
    
    # Step 4: Seed database with sample data
    print("\n🌱 Seeding Database...")
    print("-" * 70)
    seed_database(db)
    
    print("\n✅ System initialized successfully!")
    print("   Database ready for operations.")
    
    # Main menu loop
    while True:
        try:
            display_menu()
            choice = input("\nSelect an option (0-11): ").strip()
            
            if choice == "1":
                demonstrate_crud_operations(db)
            elif choice == "2":
                demonstrate_advanced_queries(db)
            elif choice == "3":
                demonstrate_aggregation_framework(db)
            elif choice == "4":
                demonstrate_indexing(db)
            elif choice == "5":
                demonstrate_bulk_operations(db)
            elif choice == "6":
                demonstrate_text_search(db)
            elif choice == "7":
                demonstrate_analytics_reports(db)
            elif choice == "8":
                show_database_statistics(db)
            elif choice == "9":
                db = reset_and_reseed(db, client)
            elif choice == "10":
                view_all_collections(db)
            elif choice == "11":
                # Run all demonstrations
                print("\n🎯 Running ALL Demonstrations...")
                print("-" * 70)
                demonstrate_crud_operations(db)
                demonstrate_advanced_queries(db)
                demonstrate_aggregation_framework(db)
                demonstrate_indexing(db)
                demonstrate_bulk_operations(db)
                demonstrate_text_search(db)
                demonstrate_analytics_reports(db)
                show_database_statistics(db)
                
                print("\n" + "="*70)
                print("✅ ALL DEMONSTRATIONS COMPLETED!")
                print("="*70)
                print("\n📚 MongoDB Concepts Demonstrated:")
                print("   ✅ Schema Validation with $jsonSchema")
                print("   ✅ Indexing Strategies (Unique, Compound, Text)")
                print("   ✅ CRUD Operations (Create, Read, Update, Delete)")
                print("   ✅ Advanced Queries ($gt, $in, $regex, projections)")
                print("   ✅ Aggregation Framework ($match, $group, $lookup, $unwind, $facet)")
                print("   ✅ Bulk Operations (updateMany)")
                print("   ✅ Full-Text Search")
                print("   ✅ Real-World Analytics & Reporting")
                print("   ✅ Data Modeling (Embedded & Referenced Documents)")
                print("   ✅ Soft Delete Pattern")
                print("\n🎓 Enterprise-grade MongoDB demonstration complete!")
                
            elif choice == "0":
                print("\n" + "="*70)
                print("👋 Thank you Mr Ghlela for using the University Registration System!")
                print("="*70)
                print("\n   Closing database connection...")
                client.close()
                print("   Connection closed successfully.")
                print("   Goodbye!\n")
                print("="*70)
                break
            else:
                print("\n❌ Invalid option. Please select 0-11.")
            
            # Pause before showing menu again
            if choice != "0":
                input("\n⏸️  Press Enter to return to main menu...")
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Operation cancelled by user.")
            confirm_exit = input("Do you want to exit? (yes/no): ").strip().lower()
            if confirm_exit == "yes":
                print("\n👋 Closing database connection...")
                client.close()
                print("   Goodbye!\n")
                break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            print("   Please try again.")
            input("\n⏸️  Press Enter to continue...")



if __name__ == "__main__":
    main()

