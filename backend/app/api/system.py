from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
import json
import io
from datetime import datetime

from ..database import get_db
from ..schemas.schemas import User, UserCreate, OperationLog, APIResponse, SystemNotice, SystemNoticeCreate, sanitize_dict
from ..services.system_service import (
    create_system_user,
    get_users,
    get_user_by_id,
    update_user,
    delete_user,
    log_operation,
    get_operation_logs,
    get_user_operation_logs,
    export_database,
    import_database,
    create_notice,
    get_notices,
    update_notice,
    delete_notice
)
from .dependencies import get_current_admin, get_current_active_user
from ..models.models import User as UserModel

router = APIRouter(prefix="/api/system", tags=["system"])

# 创建用户（管理员）
@router.post("/users", response_model=User)
async def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    try:
        db_user = create_system_user(db, user)
        
        # 记录操作日志
        if request:
            ip_address = request.client.host
            log_operation(db, current_user.id, f"创建用户: {user.username}", ip_address)
        
        return db_user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取用户列表（管理员）
@router.get("/users", response_model=List[User])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    users = get_users(db, skip=skip, limit=limit)
    return users

# 获取用户详情（教师和管理员）
@router.get("/users/{user_id}", response_model=User)
async def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    return user

# 更新用户信息（管理员）
@router.put("/users/{user_id}", response_model=User)
async def update_user_info(
    user_id: int,
    user_data: Dict,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    try:
        if user_id == current_user.id and "role" in user_data:
            del user_data["role"]
        
        user_data = sanitize_dict(user_data)
        
        user = update_user(db, user_id, user_data)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 记录操作日志
        if request:
            ip_address = request.client.host
            log_operation(db, current_user.id, f"更新用户: {user.username}", ip_address)
        
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 删除用户（管理员）
@router.delete("/users/{user_id}", response_model=APIResponse)
async def delete_user_info(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    try:
        # 不能删除自己
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能删除自己"
            )
        
        success = delete_user(db, user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 记录操作日志
        if request:
            ip_address = request.client.host
            log_operation(db, current_user.id, f"删除用户: {user_id}", ip_address)
        
        return APIResponse(
            success=True,
            message="用户删除成功"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取操作日志（管理员）
@router.get("/logs", response_model=List[OperationLog])
async def get_all_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    logs = get_operation_logs(db, skip=skip, limit=limit)
    return logs

# 获取用户的操作日志（管理员）
@router.get("/logs/user/{user_id}", response_model=List[OperationLog])
async def get_user_logs(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    logs = get_user_operation_logs(db, user_id, skip=skip, limit=limit)
    return logs

# 审核用户（管理员）
@router.put("/users/{user_id}/approve", response_model=APIResponse)
async def approve_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    from ..models.models import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 检查是否已经审核过
    if user.status == "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已激活"
        )
    
    # 更新用户状态为active
    user.status = "active"
    db.commit()
    db.refresh(user)
    
    # 记录操作日志
    if request:
        ip_address = request.client.host
        log_operation(db, current_user.id, f"审核用户: {user.username}", ip_address)
    
    return APIResponse(
        success=True,
        message=f"用户 {user.username} 已激活"
    )

# 拒绝用户（管理员）
@router.put("/users/{user_id}/reject", response_model=APIResponse)
async def reject_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    from ..models.models import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 检查是否已经审核过
    if user.status == "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已激活，无法拒绝"
        )
    
    # 更新用户状态为rejected
    user.status = "rejected"
    db.commit()
    db.refresh(user)
    
    # 记录操作日志
    if request:
        ip_address = request.client.host
        log_operation(db, current_user.id, f"拒绝用户: {user.username}", ip_address)
    
    return APIResponse(
        success=True,
        message=f"用户 {user.username} 已拒绝"
    )

# ==================== 数据备份恢复 ====================

# 导出数据库（管理员）
@router.get("/backup/export")
async def export_data(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    try:
        data = export_database(db)
        
        # 记录操作日志
        if request:
            ip_address = request.client.host
            log_operation(db, current_user.id, "导出数据库备份", ip_address)
        
        # 生成JSON文件
        json_str = json.dumps(data, ensure_ascii=False, indent=2, default=str)
        json_bytes = json_str.encode('utf-8')
        
        return StreamingResponse(
            io.BytesIO(json_bytes),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导出失败: {str(e)}"
        )

# 导入数据库（管理员）
@router.post("/backup/import", response_model=APIResponse)
async def import_data(
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        body = await request.body()
        data = json.loads(body)
        
        result = import_database(db, data)
        
        # 记录操作日志
        ip_address = request.client.host
        log_operation(db, current_user.id, f"导入数据库备份: {result}", ip_address)
        
        return APIResponse(
            success=True,
            message=f"导入成功: {result}"
        )
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的JSON格式"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"导入失败: {str(e)}"
        )

# ==================== 系统公告管理 ====================

# 获取公告列表
@router.get("/notices", response_model=List[SystemNotice])
async def get_all_notices(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    notices = get_notices(db)
    return notices

# 创建公告（管理员）
@router.post("/notices", response_model=SystemNotice)
async def create_new_notice(
    notice: SystemNoticeCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    db_notice = create_notice(db, notice, current_user.id)
    
    # 记录操作日志
    if request:
        ip_address = request.client.host
        log_operation(db, current_user.id, f"发布公告: {notice.title}", ip_address)
    
    return db_notice

# 更新公告（管理员）
@router.put("/notices/{notice_id}", response_model=SystemNotice)
async def update_existing_notice(
    notice_id: int,
    notice_data: Dict,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    notice_data = sanitize_dict(notice_data)
    notice = update_notice(db, notice_id, notice_data)
    if not notice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="公告不存在"
        )
    
    # 记录操作日志
    if request:
        ip_address = request.client.host
        log_operation(db, current_user.id, f"更新公告: {notice.title}", ip_address)
    
    return notice

# 删除公告（管理员）
@router.delete("/notices/{notice_id}", response_model=APIResponse)
async def delete_existing_notice(
    notice_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin),
    request: Request = None
):
    success = delete_notice(db, notice_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="公告不存在"
        )
    
    # 记录操作日志
    if request:
        ip_address = request.client.host
        log_operation(db, current_user.id, f"删除公告: {notice_id}", ip_address)
    
    return APIResponse(
        success=True,
        message="公告删除成功"
    )
