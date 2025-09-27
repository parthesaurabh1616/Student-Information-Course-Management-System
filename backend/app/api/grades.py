from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Grade, Student, Course, Faculty
from app.schemas.schemas import GradeCreate, GradeUpdate, Grade as GradeSchema

router = APIRouter()

@router.post("/", response_model=GradeSchema)
async def create_grade(
    grade: GradeCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if student exists
    student = db.query(Student).filter(Student.id == grade.student_id).first()
    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    
    # Check if course exists
    course = db.query(Course).filter(Course.id == grade.course_id).first()
    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    # Faculty can only grade their own courses
    if current_user["role"] == "faculty":
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if course.instructor_id != faculty.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    # Find enrollment
    from app.models.models import Enrollment
    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == grade.student_id,
        Enrollment.course_id == grade.course_id,
        Enrollment.status == "active"
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=400,
            detail="Student not enrolled in this course"
        )
    
    # Calculate percentage and letter grade
    percentage = (grade.score / grade.max_score) * 100
    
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
    
    # Get grader (faculty)
    grader_id = None
    if current_user["role"] == "faculty":
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        grader_id = faculty.id
    
    db_grade = Grade(
        student_id=grade.student_id,
        course_id=grade.course_id,
        enrollment_id=enrollment.id,
        assignment_type=grade.assignment_type,
        score=grade.score,
        max_score=grade.max_score,
        percentage=percentage,
        letter_grade=letter_grade,
        feedback=grade.feedback,
        graded_by=grader_id
    )
    
    db.add(db_grade)
    db.commit()
    db.refresh(db_grade)
    
    return db_grade

@router.get("/", response_model=List[GradeSchema])
async def read_grades(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    grades = db.query(Grade).offset(skip).limit(limit).all()
    return grades

@router.get("/student/{student_id}", response_model=List[GradeSchema])
async def read_student_grades(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Students can only view their own grades
    if current_user["role"] == "student":
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student or student.id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    grades = db.query(Grade).filter(Grade.student_id == student_id).all()
    return grades

@router.put("/{grade_id}", response_model=GradeSchema)
async def update_grade(
    grade_id: int,
    grade_update: GradeUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(
            status_code=404,
            detail="Grade not found"
        )
    
    # Faculty can only update grades for their own courses
    if current_user["role"] == "faculty":
        course = db.query(Course).filter(Course.id == grade.course_id).first()
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if course.instructor_id != faculty.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    # Update grade fields
    update_data = grade_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grade, field, value)
    
    # Recalculate percentage and letter grade if score was updated
    if "score" in update_data or "max_score" in update_data:
        percentage = (grade.score / grade.max_score) * 100
        grade.percentage = percentage
        
        if percentage >= 90:
            grade.letter_grade = "A"
        elif percentage >= 80:
            grade.letter_grade = "B"
        elif percentage >= 70:
            grade.letter_grade = "C"
        elif percentage >= 60:
            grade.letter_grade = "D"
        else:
            grade.letter_grade = "F"
    
    db.commit()
    db.refresh(grade)
    
    return grade
