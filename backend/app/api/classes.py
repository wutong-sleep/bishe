from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel, Field

from ..database import get_db
from ..services.class_service import (
    create_class,
    get_classes,
    get_class_by_id,
    update_class,
    delete_class
)
from .dependencies import get_current_admin, get_current_active_user
from ..models.models import User as UserModel

router = APIRouter(prefix="/api/classes", tags=["classes"])

class ClassCreate(BaseModel):
    class_code: str
    class_name: str = Field(..., min_length=1)
    image_url: str = None
    department: str = None
    major: str = None
    head_teacher: str = None
    student_count: int = 0

class ClassUpdate(BaseModel):
    class_name: str = None
    image_url: str = None
    department: str = None
    major: str = None
    head_teacher: str = None
    student_count: int = None

class ClassResponse(BaseModel):
    id: int
    class_code: str
    class_name: str
    image_url: str = None
    department: str = None
    major: str = None
    head_teacher: str = None
    student_count: int = 0

    class Config:
        from_attributes = True

@router.post("", response_model=ClassResponse)
async def create_new_class(
    class_data: ClassCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        db_class = create_class(db, class_data)
        return db_class
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("", response_model=List[ClassResponse])
async def get_all_classes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    classes = get_classes(db, skip=skip, limit=limit)
    return classes

@router.get("/{class_id}", response_model=ClassResponse)
async def get_class_detail(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    db_class = get_class_by_id(db, class_id)
    if not db_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="班级不存在"
        )
    return db_class

@router.put("/{class_id}", response_model=ClassResponse)
async def update_class_info(
    class_id: int,
    class_data: dict,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    db_class = update_class(db, class_id, class_data)
    if not db_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="班级不存在"
        )
    return db_class

@router.delete("/{class_id}")
async def delete_class_info(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    success = delete_class(db, class_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="班级不存在"
        )
    return {"success": True, "message": "班级删除成功"}