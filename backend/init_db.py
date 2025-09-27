from sqlalchemy import create_engine
from app.core.database import Base
from app.models.models import User, Student, Faculty, Course, Enrollment, Grade
from app.core.security import get_password_hash
import os

# Database URL
DATABASE_URL = "sqlite:///./student_management.db"

def create_tables():
    """Create all database tables"""
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

def create_sample_data():
    """Create sample data for testing"""
    engine = create_engine(DATABASE_URL)
    
    # Import here to avoid circular imports
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Create admin user
        admin_user = User(
            username="admin",
            email="admin@university.edu",
            hashed_password=get_password_hash("admin123"),
            role="admin"
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        # Create faculty users
        faculty1 = User(
            username="prof_smith",
            email="smith@university.edu",
            hashed_password=get_password_hash("faculty123"),
            role="faculty"
        )
        db.add(faculty1)
        db.commit()
        db.refresh(faculty1)
        
        faculty2 = User(
            username="prof_johnson",
            email="johnson@university.edu",
            hashed_password=get_password_hash("faculty123"),
            role="faculty"
        )
        db.add(faculty2)
        db.commit()
        db.refresh(faculty2)
        
        # Create faculty profiles
        faculty_profile1 = Faculty(
            user_id=faculty1.id,
            faculty_id="FAC001",
            first_name="John",
            last_name="Smith",
            department="Computer Science",
            phone="555-0101",
            email="smith@university.edu",
            specialization="Machine Learning, Data Science"
        )
        db.add(faculty_profile1)
        
        faculty_profile2 = Faculty(
            user_id=faculty2.id,
            faculty_id="FAC002",
            first_name="Sarah",
            last_name="Johnson",
            department="Mathematics",
            phone="555-0102",
            email="johnson@university.edu",
            specialization="Statistics, Applied Mathematics"
        )
        db.add(faculty_profile2)
        db.commit()
        
        # Create student users
        student_users = [
            ("student1", "student1@university.edu", "STU001", "Alice", "Johnson", "Computer Science", 3),
            ("student2", "student2@university.edu", "STU002", "Bob", "Smith", "Mathematics", 2),
            ("student3", "student3@university.edu", "STU003", "Carol", "Davis", "Computer Science", 4),
            ("student4", "student4@university.edu", "STU004", "David", "Wilson", "Physics", 1),
            ("student5", "student5@university.edu", "STU005", "Eva", "Brown", "Mathematics", 3),
        ]
        
        student_profiles = []
        for username, email, student_id, first_name, last_name, major, year in student_users:
            # Create user
            user = User(
                username=username,
                email=email,
                hashed_password=get_password_hash("student123"),
                role="student"
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            
            # Create student profile
            student = Student(
                user_id=user.id,
                student_id=student_id,
                first_name=first_name,
                last_name=last_name,
                major=major,
                year_of_study=year,
                gpa=3.0 + (hash(student_id) % 100) / 100  # Random GPA between 3.0-4.0
            )
            db.add(student)
            student_profiles.append(student)
        
        db.commit()
        
        # Create courses
        courses = [
            ("CS101", "Introduction to Programming", "Learn basic programming concepts", 3, faculty_profile1.id, "Computer Science"),
            ("CS201", "Data Structures", "Advanced programming and data structures", 3, faculty_profile1.id, "Computer Science"),
            ("CS301", "Machine Learning", "Introduction to ML algorithms", 3, faculty_profile1.id, "Computer Science"),
            ("MATH101", "Calculus I", "Differential and integral calculus", 4, faculty_profile2.id, "Mathematics"),
            ("MATH201", "Linear Algebra", "Vector spaces and linear transformations", 3, faculty_profile2.id, "Mathematics"),
            ("STAT101", "Statistics", "Basic statistical concepts", 3, faculty_profile2.id, "Mathematics"),
        ]
        
        course_objects = []
        for course_code, course_name, description, credits, instructor_id, department in courses:
            course = Course(
                course_code=course_code,
                course_name=course_name,
                description=description,
                credits=credits,
                instructor_id=instructor_id,
                department=department,
                max_students=30
            )
            db.add(course)
            course_objects.append(course)
        
        db.commit()
        
        # Create enrollments
        enrollments = [
            (student_profiles[0].id, course_objects[0].id, "Fall", 2024),
            (student_profiles[0].id, course_objects[1].id, "Fall", 2024),
            (student_profiles[1].id, course_objects[3].id, "Fall", 2024),
            (student_profiles[1].id, course_objects[4].id, "Fall", 2024),
            (student_profiles[2].id, course_objects[0].id, "Fall", 2024),
            (student_profiles[2].id, course_objects[2].id, "Fall", 2024),
            (student_profiles[3].id, course_objects[3].id, "Fall", 2024),
            (student_profiles[4].id, course_objects[4].id, "Fall", 2024),
            (student_profiles[4].id, course_objects[5].id, "Fall", 2024),
        ]
        
        enrollment_objects = []
        for student_id, course_id, semester, year in enrollments:
            enrollment = Enrollment(
                student_id=student_id,
                course_id=course_id,
                semester=semester,
                year=year,
                status="active"
            )
            db.add(enrollment)
            enrollment_objects.append(enrollment)
            
            # Update course enrollment count
            course = next(c for c in course_objects if c.id == course_id)
            course.current_enrollment += 1
        
        db.commit()
        
        # Create grades
        grade_data = [
            (student_profiles[0].id, course_objects[0].id, enrollment_objects[0].id, "Quiz", 85, 100),
            (student_profiles[0].id, course_objects[0].id, enrollment_objects[0].id, "Midterm", 78, 100),
            (student_profiles[0].id, course_objects[1].id, enrollment_objects[1].id, "Quiz", 92, 100),
            (student_profiles[1].id, course_objects[3].id, enrollment_objects[2].id, "Quiz", 88, 100),
            (student_profiles[1].id, course_objects[3].id, enrollment_objects[2].id, "Midterm", 76, 100),
            (student_profiles[2].id, course_objects[0].id, enrollment_objects[4].id, "Quiz", 95, 100),
            (student_profiles[2].id, course_objects[2].id, enrollment_objects[5].id, "Project", 89, 100),
            (student_profiles[3].id, course_objects[3].id, enrollment_objects[6].id, "Quiz", 82, 100),
            (student_profiles[4].id, course_objects[4].id, enrollment_objects[7].id, "Quiz", 91, 100),
            (student_profiles[4].id, course_objects[5].id, enrollment_objects[8].id, "Midterm", 84, 100),
        ]
        
        for student_id, course_id, enrollment_id, assignment_type, score, max_score in grade_data:
            percentage = (score / max_score) * 100
            
            # Determine letter grade
            if percentage >= 90:
                letter_grade = "A"
            elif percentage >= 80:
                letter_grade = "B"
            elif percentage >= 70:
                letter_grade = "C"
            elif percentage >= 60:
                letter_grade = "D"
            else:
                letter_grade = "F"
            
            grade = Grade(
                student_id=student_id,
                course_id=course_id,
                enrollment_id=enrollment_id,
                assignment_type=assignment_type,
                score=score,
                max_score=max_score,
                percentage=percentage,
                letter_grade=letter_grade,
                graded_by=faculty_profile1.id
            )
            db.add(grade)
        
        db.commit()
        print("Sample data created successfully!")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_tables()
    create_sample_data()
