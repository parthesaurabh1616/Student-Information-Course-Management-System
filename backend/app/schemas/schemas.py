from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Student Schemas
class StudentBase(BaseModel):
    student_id: str
    first_name: str
    last_name: str
    date_of_birth: Optional[datetime] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    major: Optional[str] = None
    year_of_study: Optional[int] = None

class StudentCreate(StudentBase):
    username: str
    email: EmailStr
    password: str

class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    major: Optional[str] = None
    year_of_study: Optional[int] = None

class Student(StudentBase):
    id: int
    user_id: int
    gpa: float
    created_at: datetime
    
    class Config:
        from_attributes = True

# Faculty Schemas
class FacultyBase(BaseModel):
    faculty_id: str
    first_name: str
    last_name: str
    department: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    specialization: Optional[str] = None

class FacultyCreate(FacultyBase):
    username: str
    password: str

class FacultyUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    department: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    specialization: Optional[str] = None

class Faculty(FacultyBase):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Course Schemas
class CourseBase(BaseModel):
    course_code: str
    course_name: str
    description: Optional[str] = None
    credits: int
    department: Optional[str] = None
    prerequisites: Optional[str] = None
    max_students: int = 30

class CourseCreate(CourseBase):
    instructor_id: int

class CourseUpdate(BaseModel):
    course_name: Optional[str] = None
    description: Optional[str] = None
    credits: Optional[int] = None
    department: Optional[str] = None
    prerequisites: Optional[str] = None
    max_students: Optional[int] = None

class Course(CourseBase):
    id: int
    instructor_id: int
    current_enrollment: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Enrollment Schemas
class EnrollmentBase(BaseModel):
    student_id: int
    course_id: int
    semester: str
    year: int

class EnrollmentCreate(EnrollmentBase):
    pass

class Enrollment(EnrollmentBase):
    id: int
    enrollment_date: datetime
    status: str
    
    class Config:
        from_attributes = True

# Grade Schemas
class GradeBase(BaseModel):
    student_id: int
    course_id: int
    assignment_type: str
    score: float
    max_score: float
    feedback: Optional[str] = None

class GradeCreate(GradeBase):
    pass

class GradeUpdate(BaseModel):
    score: Optional[float] = None
    max_score: Optional[float] = None
    feedback: Optional[str] = None

class Grade(GradeBase):
    id: int
    enrollment_id: int
    percentage: float
    letter_grade: str
    graded_at: datetime
    
    class Config:
        from_attributes = True
