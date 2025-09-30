from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Attendance, Student, Course

router = APIRouter()

@router.post("/mark")
async def mark_attendance(
    student_id: int,
    course_id: int,
    status: str,
    attendance_date: date = date.today(),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Simple attendance marking endpoint"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Create attendance record
    attendance = Attendance(
        student_id=student_id,
        course_id=course_id,
        date=attendance_date,
        status=status
    )
    
    db.add(attendance)
    db.commit()
    
    return {"message": "Attendance marked successfully", "attendance_id": attendance.id}

@router.get("/student/{student_id}")
async def get_student_attendance(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get attendance for a student"""
    if current_user["role"] not in ["admin", "faculty", "student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    attendance_records = db.query(Attendance).filter(Attendance.student_id == student_id).all()
    
    result = []
    for record in attendance_records:
        student = db.query(Student).filter(Student.id == record.student_id).first()
        course = db.query(Course).filter(Course.id == record.course_id).first()
        
        result.append({
            "id": record.id,
            "student_name": f"{student.first_name} {student.last_name}",
            "course_name": course.course_name,
            "date": record.date,
            "status": record.status
        })
    
    return result