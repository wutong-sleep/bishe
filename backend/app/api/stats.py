from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from datetime import date

from ..database import get_db
from ..schemas.schemas import APIResponse
from ..services.stats_service import (
    get_student_attendance_stats,
    get_course_attendance_stats,
    get_course_student_stats,
    get_attendance_stats_by_period,
    get_attendance_trend
)
from .dependencies import get_current_teacher, get_current_student, get_current_active_user
from ..models.models import User

router = APIRouter(prefix="/api/stats", tags=["stats"])

# 获取学生的考勤统计（学生或教师）
@router.get("/student/{student_id}", response_model=Dict)
async def get_student_stats(
    student_id: int,
    course_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 只有学生自己、该课程的教师或管理员可以查看
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    stats = get_student_attendance_stats(db, student_id, course_id)
    return stats

# 获取课程的考勤统计（教师）
@router.get("/course/{course_id}", response_model=Dict)
async def get_course_stats(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    stats = get_course_attendance_stats(db, course_id)
    return stats

# 获取课程的学生考勤统计列表（教师）
@router.get("/course/{course_id}/students", response_model=List[Dict])
async def get_course_students_stats(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    stats_list = get_course_student_stats(db, course_id)
    return stats_list

# 获取时间段内的考勤统计（教师）
@router.get("/period", response_model=Dict)
async def get_period_stats(
    start_date: date,
    end_date: date,
    course_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    stats = get_attendance_stats_by_period(db, start_date, end_date, course_id)
    return stats

# 获取最近N天的考勤趋势（教师）
@router.get("/trend", response_model=List[Dict])
async def get_stats_trend(
    days: int = 30,
    course_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    trend = get_attendance_trend(db, days, course_id)
    return trend
