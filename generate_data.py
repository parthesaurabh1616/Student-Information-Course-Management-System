#!/usr/bin/env python3
"""
Data generation script for ML model training
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_sample_data():
    """Generate comprehensive sample data for ML model training"""
    
    print("📊 Generating sample data for ML model training...")
    
    # Set random seed for reproducibility
    np.random.seed(42)
    random.seed(42)
    
    # Generate students data
    students_data = []
    majors = ["Computer Science", "Mathematics", "Physics", "Chemistry", "Biology", "Engineering"]
    
    for i in range(200):
        student = {
            'id': i + 1,
            'student_id': f"STU{i+1:03d}",
            'first_name': f"Student{i+1}",
            'last_name': f"LastName{i+1}",
            'major': random.choice(majors),
            'year_of_study': random.randint(1, 4),
            'gpa': round(np.random.normal(3.2, 0.8), 2),
            'phone': f"555-{random.randint(1000, 9999)}",
            'address': f"Address {i+1}",
            'date_of_birth': datetime.now() - timedelta(days=random.randint(6570, 9125))  # 18-25 years old
        }
        students_data.append(student)
    
    students_df = pd.DataFrame(students_data)
    
    # Generate courses data
    courses_data = []
    departments = ["Computer Science", "Mathematics", "Physics", "Chemistry", "Biology", "Engineering"]
    course_types = {
        "Computer Science": ["Programming", "Data Structures", "Algorithms", "Database", "Web Development", "AI/ML"],
        "Mathematics": ["Calculus", "Linear Algebra", "Statistics", "Discrete Math", "Probability"],
        "Physics": ["Mechanics", "Thermodynamics", "Electromagnetism", "Quantum Physics"],
        "Chemistry": ["Organic Chemistry", "Inorganic Chemistry", "Physical Chemistry", "Biochemistry"],
        "Biology": ["Cell Biology", "Genetics", "Ecology", "Evolution", "Molecular Biology"],
        "Engineering": ["Mechanical Engineering", "Electrical Engineering", "Civil Engineering", "Chemical Engineering"]
    }
    
    course_id = 1
    for dept in departments:
        for course_type in course_types[dept]:
            for level in [100, 200, 300, 400]:
                course = {
                    'id': course_id,
                    'course_code': f"{dept[:3].upper()}{level}",
                    'course_name': f"{course_type} {level}",
                    'description': f"Introduction to {course_type} concepts",
                    'credits': random.choice([3, 4]),
                    'department': dept,
                    'instructor_id': random.randint(1, 10),  # Assuming 10 faculty members
                    'max_students': random.choice([25, 30, 35, 40]),
                    'current_enrollment': 0  # Will be updated
                }
                courses_data.append(course)
                course_id += 1
    
    courses_df = pd.DataFrame(courses_data)
    
    # Generate enrollments data
    enrollments_data = []
    semesters = ["Fall", "Spring", "Summer"]
    years = [2022, 2023, 2024]
    
    for student_id in range(1, 201):
        # Each student enrolls in 4-8 courses
        num_courses = random.randint(4, 8)
        enrolled_courses = random.sample(range(1, len(courses_df) + 1), num_courses)
        
        for course_id in enrolled_courses:
            enrollment = {
                'id': len(enrollments_data) + 1,
                'student_id': student_id,
                'course_id': course_id,
                'semester': random.choice(semesters),
                'year': random.choice(years),
                'enrollment_date': datetime.now() - timedelta(days=random.randint(30, 365)),
                'status': random.choices(['active', 'completed', 'dropped'], weights=[0.7, 0.25, 0.05])[0]
            }
            enrollments_data.append(enrollment)
    
    enrollments_df = pd.DataFrame(enrollments_data)
    
    # Update course enrollment counts
    for course_id in courses_df['id']:
        count = len(enrollments_df[enrollments_df['course_id'] == course_id])
        courses_df.loc[courses_df['id'] == course_id, 'current_enrollment'] = count
    
    # Generate grades data
    grades_data = []
    assignment_types = ["Quiz", "Midterm", "Final", "Project", "Homework", "Lab"]
    
    for enrollment in enrollments_data:
        if enrollment['status'] in ['active', 'completed']:
            # Generate 3-6 grades per enrollment
            num_grades = random.randint(3, 6)
            
            for i in range(num_grades):
                assignment_type = random.choice(assignment_types)
                max_score = random.choice([50, 100, 150, 200])
                
                # Generate score based on student GPA and course difficulty
                student_gpa = students_df[students_df['id'] == enrollment['student_id']]['gpa'].iloc[0]
                base_score = student_gpa * 25  # Convert GPA to percentage
                
                # Add some randomness
                score = max(0, min(max_score, int(np.random.normal(base_score, 15))))
                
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
                
                grade = {
                    'id': len(grades_data) + 1,
                    'student_id': enrollment['student_id'],
                    'course_id': enrollment['course_id'],
                    'enrollment_id': enrollment['id'],
                    'assignment_type': assignment_type,
                    'score': score,
                    'max_score': max_score,
                    'percentage': round(percentage, 2),
                    'letter_grade': letter_grade,
                    'feedback': f"Good work on {assignment_type.lower()}",
                    'graded_by': random.randint(1, 10),
                    'graded_at': datetime.now() - timedelta(days=random.randint(1, 30))
                }
                grades_data.append(grade)
    
    grades_df = pd.DataFrame(grades_data)
    
    # Generate question bank for exam comparison
    questions_data = []
    subjects = ["Mathematics", "Computer Science", "Physics", "Chemistry", "Biology"]
    question_types = ["Multiple Choice", "Short Answer", "Problem Solving", "Essay"]
    
    for i in range(500):
        subject = random.choice(subjects)
        question_type = random.choice(question_types)
        
        question_text = f"Sample {question_type} question about {subject} topic {i+1}. " \
                       f"This question tests understanding of fundamental concepts in {subject.lower()}. " \
                       f"Students should demonstrate their knowledge of key principles and applications."
        
        question = {
            'id': i + 1,
            'question_text': question_text,
            'subject': subject,
            'question_type': question_type,
            'difficulty_level': random.choice(['Easy', 'Medium', 'Hard']),
            'points': random.choice([5, 10, 15, 20]),
            'created_at': datetime.now() - timedelta(days=random.randint(1, 365))
        }
        questions_data.append(question)
    
    questions_df = pd.DataFrame(questions_data)
    
    # Save data to CSV files
    os.makedirs("data", exist_ok=True)
    
    students_df.to_csv("data/students.csv", index=False)
    courses_df.to_csv("data/courses.csv", index=False)
    enrollments_df.to_csv("data/enrollments.csv", index=False)
    grades_df.to_csv("data/grades.csv", index=False)
    questions_df.to_csv("data/questions.csv", index=False)
    
    print("✅ Sample data generated successfully!")
    print(f"📊 Generated {len(students_df)} students")
    print(f"📚 Generated {len(courses_df)} courses")
    print(f"📝 Generated {len(enrollments_df)} enrollments")
    print(f"📈 Generated {len(grades_df)} grades")
    print(f"❓ Generated {len(questions_df)} questions")
    print("\nFiles saved in 'data/' directory")

if __name__ == "__main__":
    generate_sample_data()
