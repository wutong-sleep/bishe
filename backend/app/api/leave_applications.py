from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.schemas import LeaveApplication, LeaveApplicationCreate, LeaveApplicationApprove, APIResponse
from ..services.leave_service import (
    create_leave_application,
    get_leave_applications_by_student,
    get_leave_applications_for_teacher,
    get_leave_application_by_id,
    approve_leave_application,
    delete_leave_application
)
from .dependencies import get_current_teacher, get_current_student, get_current_active_user, get_current_admin
from ..models.models import User

router = APIRouter(prefix="/api/leave-applications", tags=["leave-applications"])

# 创建请假申请（学生）
@router.post("", response_model=LeaveApplication)
async def create_new_leave_application(
    leave_application: LeaveApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    try:
        # 确保学生只能为自己创建请假申请
        if leave_application.student_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只能为自己创建请假申请"
            )
        
        db_leave_application = create_leave_application(db, leave_application)
        return db_leave_application
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取学生的请假申请（学生）
@router.get("/student/{student_id}", response_model=List[LeaveApplication])
async def get_student_leave_applications(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 只有学生自己或管理员可以查看
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    leave_applications = get_leave_applications_by_student(db, student_id)
    return leave_applications

# 获取教师需要审批的请假申请（教师）
@router.get("/teacher/{teacher_id}", response_model=List[LeaveApplication])
async def get_teacher_leave_applications(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    # 只有教师自己可以查看
    if current_user.id != teacher_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    leave_applications = get_leave_applications_for_teacher(db, teacher_id)
    return leave_applications

# 获取所有请假申请（管理员）
@router.get("/all", response_model=List[LeaveApplication])
async def get_all_leave_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    from ..models.models import LeaveApplication as LeaveApplicationModel
    leave_applications = db.query(LeaveApplicationModel).order_by(LeaveApplicationModel.created_at.desc()).all()
    return leave_applications

# 获取请假申请详情
@router.get("/{leave_application_id}", response_model=LeaveApplication)
async def get_leave_application_detail(
    leave_application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    leave_application = get_leave_application_by_id(db, leave_application_id)
    if not leave_application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="请假申请不存在"
        )
    
    # 只有学生自己、该课程的教师或管理员可以查看
    if current_user.role == "student" and current_user.id != leave_application.student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    if current_user.role == "teacher" and current_user.id != leave_application.teacher_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    return leave_application

# 审批请假申请（教师或管理员）
@router.put("/{leave_application_id}/approve", response_model=LeaveApplication)
async def approve_existing_leave_application(
    leave_application_id: int,
    approval: LeaveApplicationApprove,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以审批
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        is_admin = current_user.role == "admin"
        leave_application = approve_leave_application(db, leave_application_id, approval.status, current_user.id, is_admin)
        if not leave_application:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="请假申请不存在或不属于该教师"
            )
        return leave_application
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 删除请假申请（学生，只能删除待审批的）
@router.delete("/{leave_application_id}", response_model=APIResponse)
async def delete_existing_leave_application(
    leave_application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    success = delete_leave_application(db, leave_application_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="请假申请不存在或已审批"
        )
    return APIResponse(
        success=True,
        message="请假申请删除成功"
    )
