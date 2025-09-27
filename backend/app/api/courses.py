from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Course, Faculty
from app.schemas.schemas import CourseCreate, CourseUpdate, Course as CourseSchema

router = APIRouter()

@router.post("/", response_model=CourseSchema)
async def create_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if course code already exists
    db_course = db.query(Course).filter(Course.course_code == course.course_code).first()
    if db_course:
        raise HTTPException(
            status_code=400,
            detail="Course code already exists"
        )
    
    # Verify instructor exists
    instructor = db.query(Faculty).filter(Faculty.id == course.instructor_id).first()
    if not instructor:
        raise HTTPException(
            status_code=404,
            detail="Instructor not found"
        )
    
    db_course = Course(
        course_code=course.course_code,
        course_name=course.course_name,
        description=course.description,
        credits=course.credits,
        instructor_id=course.instructor_id,
        department=course.department,
        prerequisites=course.prerequisites,
        max_students=course.max_students
    )
    
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    
    return db_course

@router.get("/", response_model=List[CourseSchema])
async def read_courses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    courses = db.query(Course).offset(skip).limit(limit).all()
    return courses

@router.get("/{course_id}", response_model=CourseSchema)
async def read_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    return course

@router.put("/{course_id}", response_model=CourseSchema)
async def update_course(
    course_id: int,
    course_update: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    # Faculty can only update their own courses
    if current_user["role"] == "faculty":
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if course.instructor_id != faculty.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    # Update course fields
    update_data = course_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(course, field, value)
    
    db.commit()
    db.refresh(course)
    
    return course

@router.delete("/{course_id}")
async def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )
    
    db.delete(course)
    db.commit()
    
    return {"message": "Course deleted successfully"}
