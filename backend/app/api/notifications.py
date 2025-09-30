from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Notification, Student, Course, Faculty, Enrollment

router = APIRouter()

class NotificationCreate(BaseModel):
    title: str
    message: str
    notification_type: str
    target_audience: str
    target_course_id: Optional[int] = None

class NotificationUpdate(BaseModel):
    title: Optional[str] = None
    message: Optional[str] = None
    is_read: Optional[bool] = None

@router.post("/create")
async def create_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new notification"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get sender (faculty) ID
    sender_id = None
    if current_user["role"] == "faculty":
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        sender_id = faculty.id
    
    # Validate target course if specified
    if notification_data.target_course_id:
        course = db.query(Course).filter(Course.id == notification_data.target_course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Target course not found")
    
    # Create notification
    notification = Notification(
        title=notification_data.title,
        message=notification_data.message,
        notification_type=notification_data.notification_type,
        sender_id=sender_id,
        target_audience=notification_data.target_audience,
        target_course_id=notification_data.target_course_id
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    return {
        "message": "Notification created successfully",
        "notification_id": notification.id
    }

@router.get("/")
async def get_notifications(
    notification_type: Optional[str] = None,
    is_read: Optional[bool] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get notifications for the current user"""
    
    # Build query based on user role and permissions
    query = db.query(Notification)
    
    if current_user["role"] == "student":
        # Students can see notifications targeted to them
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student:
            return []
        
        # Get student's enrolled courses
        enrollments = db.query(Enrollment).filter(
            and_(
                Enrollment.student_id == student.id,
                Enrollment.status == "active"
            )
        ).all()
        
        course_ids = [e.course_id for e in enrollments]
        
        # Filter notifications for students
        query = query.filter(
            or_(
                Notification.target_audience == "all",
                Notification.target_audience == "students",
                and_(
                    Notification.target_audience == "specific_course",
                    Notification.target_course_id.in_(course_ids)
                )
            )
        )
    
    elif current_user["role"] == "faculty":
        # Faculty can see notifications targeted to them and their courses
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if not faculty:
            return []
        
        # Get faculty's courses
        courses = db.query(Course).filter(Course.instructor_id == faculty.id).all()
        course_ids = [c.id for c in courses]
        
        # Filter notifications for faculty
        query = query.filter(
            or_(
                Notification.target_audience == "all",
                Notification.target_audience == "faculty",
                and_(
                    Notification.target_audience == "specific_course",
                    Notification.target_course_id.in_(course_ids)
                ),
                Notification.sender_id == faculty.id  # Notifications they sent
            )
        )
    
    elif current_user["role"] == "admin":
        # Admins can see all notifications
        pass
    
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid user role"
        )
    
    # Apply additional filters
    if notification_type:
        query = query.filter(Notification.notification_type == notification_type)
    
    if is_read is not None:
        query = query.filter(Notification.is_read == is_read)
    
    # Order by creation date (newest first) and limit results
    notifications = query.order_by(Notification.created_at.desc()).limit(limit).all()
    
    # Format response
    result = []
    for notification in notifications:
        sender_name = None
        if notification.sender_id:
            sender = db.query(Faculty).filter(Faculty.id == notification.sender_id).first()
            if sender:
                sender_name = f"{sender.first_name} {sender.last_name}"
        
        course_name = None
        if notification.target_course_id:
            course = db.query(Course).filter(Course.id == notification.target_course_id).first()
            if course:
                course_name = course.course_name
        
        result.append({
            "id": notification.id,
            "title": notification.title,
            "message": notification.message,
            "notification_type": notification.notification_type,
            "sender_name": sender_name,
            "target_audience": notification.target_audience,
            "course_name": course_name,
            "is_read": notification.is_read,
            "created_at": notification.created_at
        })
    
    return result

@router.get("/unread-count")
async def get_unread_count(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get count of unread notifications for the current user"""
    
    # Use the same filtering logic as get_notifications
    query = db.query(Notification).filter(Notification.is_read == False)
    
    if current_user["role"] == "student":
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student:
            return {"unread_count": 0}
        
        enrollments = db.query(Enrollment).filter(
            and_(
                Enrollment.student_id == student.id,
                Enrollment.status == "active"
            )
        ).all()
        
        course_ids = [e.course_id for e in enrollments]
        
        query = query.filter(
            or_(
                Notification.target_audience == "all",
                Notification.target_audience == "students",
                and_(
                    Notification.target_audience == "specific_course",
                    Notification.target_course_id.in_(course_ids)
                )
            )
        )
    
    elif current_user["role"] == "faculty":
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if not faculty:
            return {"unread_count": 0}
        
        courses = db.query(Course).filter(Course.instructor_id == faculty.id).all()
        course_ids = [c.id for c in courses]
        
        query = query.filter(
            or_(
                Notification.target_audience == "all",
                Notification.target_audience == "faculty",
                and_(
                    Notification.target_audience == "specific_course",
                    Notification.target_course_id.in_(course_ids)
                )
            )
        )
    
    elif current_user["role"] == "admin":
        pass  # Admins see all notifications
    
    unread_count = query.count()
    return {"unread_count": unread_count}

@router.put("/{notification_id}")
async def update_notification(
    notification_id: int,
    notification_update: NotificationUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update a notification (mark as read/unread, etc.)"""
    
    # Get notification
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    # Check permissions
    if current_user["role"] == "faculty":
        if notification.sender_id:
            faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
            if faculty.id != notification.sender_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You can only update your own notifications"
                )
    
    # Update notification
    if notification_update.title is not None:
        notification.title = notification_update.title
    if notification_update.message is not None:
        notification.message = notification_update.message
    if notification_update.is_read is not None:
        notification.is_read = notification_update.is_read
    
    db.commit()
    
    return {"message": "Notification updated successfully"}

@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Delete a notification"""
    if current_user["role"] not in ["admin", "faculty"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get notification
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    # Check permissions
    if current_user["role"] == "faculty":
        if notification.sender_id:
            faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
            if faculty.id != notification.sender_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You can only delete your own notifications"
                )
    
    db.delete(notification)
    db.commit()
    
    return {"message": "Notification deleted successfully"}

@router.post("/mark-all-read")
async def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Mark all notifications as read for the current user"""
    
    # Use the same filtering logic as get_notifications
    query = db.query(Notification).filter(Notification.is_read == False)
    
    if current_user["role"] == "student":
        student = db.query(Student).filter(Student.user_id == current_user["user"].id).first()
        if not student:
            return {"message": "No notifications to mark as read"}
        
        enrollments = db.query(Enrollment).filter(
            and_(
                Enrollment.student_id == student.id,
                Enrollment.status == "active"
            )
        ).all()
        
        course_ids = [e.course_id for e in enrollments]
        
        query = query.filter(
            or_(
                Notification.target_audience == "all",
                Notification.target_audience == "students",
                and_(
                    Notification.target_audience == "specific_course",
                    Notification.target_course_id.in_(course_ids)
                )
            )
        )
    
    elif current_user["role"] == "faculty":
        faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if not faculty:
            return {"message": "No notifications to mark as read"}
        
        courses = db.query(Course).filter(Course.instructor_id == faculty.id).all()
        course_ids = [c.id for c in courses]
        
        query = query.filter(
            or_(
                Notification.target_audience == "all",
                Notification.target_audience == "faculty",
                and_(
                    Notification.target_audience == "specific_course",
                    Notification.target_course_id.in_(course_ids)
                )
            )
        )
    
    elif current_user["role"] == "admin":
        pass  # Admins see all notifications
    
    # Mark all as read
    notifications = query.all()
    for notification in notifications:
        notification.is_read = True
    
    db.commit()
    
    return {"message": f"Marked {len(notifications)} notifications as read"}
