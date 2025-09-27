from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Enrollment, Student, Course
from app.schemas.schemas import EnrollmentCreate, Enrollment as EnrollmentSchema

router = APIRouter()

@router.post("/", response_model=EnrollmentSchema)
async def create_enrollment(
    enrollment: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "faculty", "student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Students can only enroll themselves
    if current_user["role"] == "student":
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student or student.id != enrollment.student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    # Check if student exists
    student = db.query(Student).filter(Student.id == enrollment.student_id).first()
    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    
    # Check if course exists
    course = db.query(Course).filter(Course.id == enrollment.course_id).first()
    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    # Check if already enrolled
    existing_enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == enrollment.student_id,
        Enrollment.course_id == enrollment.course_id,
        Enrollment.status == "active"
    ).first()
    
    if existing_enrollment:
        raise HTTPException(
            status_code=400,
            detail="Student already enrolled in this course"
        )
    
    # Check course capacity
    if course.current_enrollment >= course.max_students:
        raise HTTPException(
            status_code=400,
            detail="Course is full"
        )
    
    db_enrollment = Enrollment(
        student_id=enrollment.student_id,
        course_id=enrollment.course_id,
        semester=enrollment.semester,
        year=enrollment.year
    )
    
    db.add(db_enrollment)
    
    # Update course enrollment count
    course.current_enrollment += 1
    
    db.commit()
    db.refresh(db_enrollment)
    
    return db_enrollment

@router.get("/", response_model=List[EnrollmentSchema])
async def read_enrollments(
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
    
    enrollments = db.query(Enrollment).offset(skip).limit(limit).all()
    return enrollments

@router.get("/student/{student_id}", response_model=List[EnrollmentSchema])
async def read_student_enrollments(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Students can only view their own enrollments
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
    
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == student_id).all()
    return enrollments

@router.put("/{enrollment_id}/drop")
async def drop_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(
            status_code=404,
            detail="Enrollment not found"
        )
    
    # Students can only drop their own enrollments
    if current_user["role"] == "student":
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student or student.id != enrollment.student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    enrollment.status = "dropped"
    
    # Update course enrollment count
    course = db.query(Course).filter(Course.id == enrollment.course_id).first()
    if course:
        course.current_enrollment -= 1
    
    db.commit()
    
    return {"message": "Enrollment dropped successfully"}
