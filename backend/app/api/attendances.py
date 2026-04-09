from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from ..database import get_db
from ..schemas.schemas import Attendance, AttendanceCreate, APIResponse, CheckinActivity, CheckinActivityCreate, CheckinRequest, CheckinRequestCreate, CheckinRequestApprove
from ..services.attendance_service import (
    create_attendance,
    get_attendances_by_course,
    get_attendances_by_student,
    get_attendance_by_id,
    update_attendance,
    delete_attendance,
    get_student_today_attendance,
    create_checkin_activity,
    get_checkin_activities_by_course,
    get_checkin_activity_by_id,
    end_checkin_activity,
    student_checkin_with_activity,
    create_checkin_request,
    get_checkin_requests_by_student,
    get_checkin_requests_by_course,
    approve_checkin_request
)
from .dependencies import get_current_teacher, get_current_student, get_current_active_user, get_current_admin
from ..models.models import User

router = APIRouter(prefix="/api/attendances", tags=["attendances"])

# 创建考勤记录（教师）
@router.post("", response_model=Attendance)
async def create_new_attendance(
    attendance: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    try:
        db_attendance = create_attendance(db, attendance)
        return db_attendance
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取课程的考勤记录（教师或管理员）
@router.get("/course/{course_id}", response_model=List[Attendance])
async def get_course_attendances(
    course_id: int,
    attendance_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以查看
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 非管理员需要验证是否是该课程的教师
    if current_user.role != "admin":
        from ..models.models import Course
        if not db.query(Course).filter(Course.id == course_id, Course.teacher_id == current_user.id).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    
    attendances = get_attendances_by_course(db, course_id, attendance_date)
    return attendances

# 获取学生的考勤记录（学生或教师）
@router.get("/student/{student_id}", response_model=List[Attendance])
async def get_student_attendances(
    student_id: int,
    course_id: Optional[int] = None,
    attendance_date: Optional[date] = None,
    limit: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 只有学生自己、该课程的教师或管理员可以查看
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    attendances = get_attendances_by_student(db, student_id, course_id, attendance_date)
    
    # 去重：如果签到活动ID相同则只保留一条，手动考勤（无签到活动ID）按日期+课程去重
    seen = set()
    unique_attendances = []
    for att in sorted(attendances, key=lambda x: x.created_at or x.id, reverse=True):
        if att.checkin_activity_id:
            # 有签到活动ID，按签到活动ID去重
            key = ('activity', att.checkin_activity_id)
        else:
            # 无签到活动ID（手动考勤），按日期+课程去重
            key = ('manual', att.attendance_date, att.course_id)
        
        if key not in seen:
            seen.add(key)
            unique_attendances.append(att)
    
    # 如果指定了限制数量，返回最近的记录
    if limit:
        unique_attendances = unique_attendances[:limit]
    
    return unique_attendances

# 获取考勤记录详情
@router.get("/{attendance_id}", response_model=Attendance)
async def get_attendance_detail(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    attendance = get_attendance_by_id(db, attendance_id)
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="考勤记录不存在"
        )
    return attendance

# 更新考勤记录（教师或管理员）
@router.put("/{attendance_id}", response_model=Attendance)
async def update_existing_attendance(
    attendance_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以修改
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    attendance = update_attendance(db, attendance_id, status)
    if not attendance:
        raise HTTPException(
            status_code=404,
            detail="考勤记录不存在"
        )
    return attendance

# 删除考勤记录（教师）
@router.delete("/{attendance_id}", response_model=APIResponse)
async def delete_existing_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    success = delete_attendance(db, attendance_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="考勤记录不存在"
        )
    return APIResponse(
        success=True,
        message="考勤记录删除成功"
    )

# 教师发起打卡（创建打卡活动）（教师或管理员）
@router.post("/checkin-activity", response_model=CheckinActivity)
async def create_checkin(
    activity: CheckinActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以创建
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 非管理员需要验证是否是该课程的教师
    if current_user.role != "admin":
        from ..models.models import Course
        if not db.query(Course).filter(Course.id == activity.course_id, Course.teacher_id == current_user.id).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    
    try:
        db_activity = create_checkin_activity(db, activity, current_user.id)
        return db_activity
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取课程的打卡活动列表
@router.get("/checkin-activities/{course_id}", response_model=List[CheckinActivity])
async def get_checkin_activities(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 检查权限
    if current_user.role == "student":
        # 学生需要检查是否选了该课程
        from ..models.models import StudentCourse
        if not db.query(StudentCourse).filter(
            StudentCourse.student_id == current_user.id,
            StudentCourse.course_id == course_id
        ).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    elif current_user.role == "teacher":
        # 教师需要检查是否是该课程的教师
        from ..models.models import Course
        if not db.query(Course).filter(
            Course.id == course_id,
            Course.teacher_id == current_user.id
        ).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    
    activities = get_checkin_activities_by_course(db, course_id)
    return activities

# 获取打卡活动详情
@router.get("/checkin-activity/{activity_id}", response_model=CheckinActivity)
async def get_checkin_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    activity = get_checkin_activity_by_id(db, activity_id)
    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="打卡活动不存在"
        )
    
    # 检查权限
    if current_user.role == "student":
        # 学生需要检查是否选了该课程
        from ..models.models import StudentCourse
        if not db.query(StudentCourse).filter(
            StudentCourse.student_id == current_user.id,
            StudentCourse.course_id == activity.course_id
        ).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    elif current_user.role == "teacher":
        # 教师需要检查是否是该课程的教师
        if activity.teacher_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    
    return activity

# 结束打卡活动（教师或管理员）
@router.post("/checkin-activity/{activity_id}/end", response_model=CheckinActivity)
async def end_checkin(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以操作
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    is_admin = current_user.role == "admin"
    try:
        activity = end_checkin_activity(db, activity_id, current_user.id, is_admin)
        return activity
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 学生签到（关联到打卡活动）
@router.post("/checkin/{course_id}", response_model=Attendance)
async def checkin(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    try:
        attendance = student_checkin_with_activity(db, current_user.id, course_id)
        return attendance
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取学生当天的考勤状态
@router.get("/today/{course_id}", response_model=Optional[Attendance])
async def get_today_attendance(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 只有学生自己、该课程的教师或管理员可以查看
    if current_user.role == "student":
        attendance = get_student_today_attendance(db, current_user.id, course_id)
    elif current_user.role == "teacher":
        # 教师需要检查是否是该课程的教师
        from ..models.models import Course
        if not db.query(Course).filter(Course.id == course_id, Course.teacher_id == current_user.id).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
        # 教师可以查看所有学生的当天考勤
        # 这里返回的是教师查看的接口，需要调整
        attendance = None
    else:
        # 管理员可以查看所有
        attendance = None
    
    return attendance

# 教师发起签到（获取签到状态）
@router.get("/checkin/status/{course_id}", response_model=APIResponse)
async def get_checkin_status(
    course_id: int,
    activity_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    # 检查是否是该课程的教师
    from ..models.models import Course
    if not db.query(Course).filter(Course.id == course_id, Course.teacher_id == current_user.id).first():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 获取该课程的所有学生
    from ..models.models import StudentCourse, User
    students = db.query(User).join(
        StudentCourse, User.id == StudentCourse.student_id
    ).filter(
        StudentCourse.course_id == course_id,
        User.role == "student"
    ).all()
    
    # 统计签到情况
    checked_in = 0
    total_students = len(students)
    
    if activity_id:
        # 根据签到活动ID统计
        from ..models.models import Attendance
        for student in students:
            attendance = db.query(Attendance).filter(
                Attendance.course_id == course_id,
                Attendance.student_id == student.id,
                Attendance.checkin_activity_id == activity_id,
                Attendance.status == "present"
            ).first()
            if attendance:
                checked_in += 1
    else:
        # 获取今天的日期
        today = date.today()
        # 根据当天日期统计
        for student in students:
            attendance = get_student_today_attendance(db, student.id, course_id)
            if attendance and attendance.status == "present":
                checked_in += 1
    
    return APIResponse(
        success=True,
        message="签到状态获取成功",
        data={
            "course_id": course_id,
            "total_students": total_students,
            "checked_in": checked_in,
            "checkin_rate": checked_in / total_students if total_students > 0 else 0
        }
    )

# 创建补卡申请（学生）
@router.post("/checkin-request", response_model=CheckinRequest)
async def create_new_checkin_request(
    request: CheckinRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    try:
        db_request = create_checkin_request(
            db,
            current_user.id,
            request.course_id,
            request.date,
            request.time,
            request.reason,
            request.checkin_activity_id
        )
        return db_request
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取学生的补卡申请列表
@router.get("/checkin-requests/student", response_model=List[CheckinRequest])
async def get_student_checkin_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_student)
):
    requests = get_checkin_requests_by_student(db, current_user.id)
    return requests

# 获取课程的补卡申请列表（待审核，教师或管理员）
@router.get("/checkin-requests/course/{course_id}", response_model=List[CheckinRequest])
async def get_course_checkin_requests(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以查看
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 非管理员需要验证是否是该课程的教师
    if current_user.role != "admin":
        from ..models.models import Course
        if not db.query(Course).filter(Course.id == course_id, Course.teacher_id == current_user.id).first():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
    
    requests = get_checkin_requests_by_course(db, course_id)
    # 添加学生姓名
    result = []
    for req in requests:
        req_dict = {
            'id': req.id,
            'course_id': req.course_id,
            'checkin_activity_id': req.checkin_activity_id,
            'date': req.date,
            'time': req.time,
            'reason': req.reason,
            'student_id': req.student_id,
            'student_name': req.student.name if req.student else None,
            'status': req.status,
            'teacher_id': req.teacher_id,
            'created_at': req.created_at,
            'updated_at': req.updated_at
        }
        result.append(req_dict)
    return result

# 获取所有补卡申请列表（管理员）
@router.get("/checkin-requests/all", response_model=List[CheckinRequest])
async def get_all_checkin_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    from ..models.models import CheckinRequest as CheckinRequestModel
    requests = db.query(CheckinRequestModel).order_by(CheckinRequestModel.created_at.desc()).all()
    # 添加学生姓名
    result = []
    for req in requests:
        req_dict = {
            'id': req.id,
            'course_id': req.course_id,
            'checkin_activity_id': req.checkin_activity_id,
            'date': req.date,
            'time': req.time,
            'reason': req.reason,
            'student_id': req.student_id,
            'student_name': req.student.name if req.student else None,
            'status': req.status,
            'teacher_id': req.teacher_id,
            'created_at': req.created_at,
            'updated_at': req.updated_at
        }
        result.append(req_dict)
    return result

# 审批补卡申请（教师或管理员）
@router.put("/checkin-request/{request_id}", response_model=CheckinRequest)
async def approve_checkin_request_api(
    request_id: int,
    approval: CheckinRequestApprove,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以审批
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    is_admin = current_user.role == "admin"
    try:
        db_request = approve_checkin_request(
            db,
            request_id,
            current_user.id,
            approval.status,
            is_admin
        )
        return db_request
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
