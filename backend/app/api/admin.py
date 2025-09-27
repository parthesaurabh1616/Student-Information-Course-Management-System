from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.models import Faculty, User
from app.schemas.schemas import FacultyCreate, FacultyUpdate, Faculty as FacultySchema

router = APIRouter()

@router.post("/", response_model=FacultySchema)
async def create_faculty(
    faculty: FacultyCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Check if faculty ID already exists
    db_faculty = db.query(Faculty).filter(Faculty.faculty_id == faculty.faculty_id).first()
    if db_faculty:
        raise HTTPException(
            status_code=400,
            detail="Faculty ID already exists"
        )
    
    # Create user first
    from app.core.security import get_password_hash
    
    hashed_password = get_password_hash(faculty.password)
    db_user = User(
        username=faculty.username,
        email=faculty.email or f"{faculty.faculty_id}@university.edu",
        hashed_password=hashed_password,
        role="faculty"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create faculty profile
    db_faculty = Faculty(
        user_id=db_user.id,
        faculty_id=faculty.faculty_id,
        first_name=faculty.first_name,
        last_name=faculty.last_name,
        department=faculty.department,
        phone=faculty.phone,
        email=faculty.email,
        specialization=faculty.specialization
    )
    
    db.add(db_faculty)
    db.commit()
    db.refresh(db_faculty)
    
    return db_faculty

@router.get("/", response_model=List[FacultySchema])
async def read_faculty(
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
    
    faculty = db.query(Faculty).offset(skip).limit(limit).all()
    return faculty

@router.get("/{faculty_id}", response_model=FacultySchema)
async def read_faculty_by_id(
    faculty_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Faculty can only view their own profile
    if current_user["role"] == "faculty":
        db_faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if not db_faculty or db_faculty.id != faculty_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user["role"] not in ["admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    faculty = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if faculty is None:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )
    
    return faculty

@router.put("/{faculty_id}", response_model=FacultySchema)
async def update_faculty(
    faculty_id: int,
    faculty_update: FacultyUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # Faculty can only update their own profile
    if current_user["role"] == "faculty":
        db_faculty = db.query(Faculty).filter(Faculty.user_id == current_user["user"].id).first()
        if not db_faculty or db_faculty.id != faculty_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    faculty = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if faculty is None:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )
    
    # Update faculty fields
    update_data = faculty_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(faculty, field, value)
    
    db.commit()
    db.refresh(faculty)
    
    return faculty

@router.delete("/{faculty_id}")
async def delete_faculty(
    faculty_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    faculty = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if faculty is None:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )
    
    # Delete associated user
    db.query(User).filter(User.id == faculty.user_id).delete()
    db.commit()
    
    return {"message": "Faculty deleted successfully"}
