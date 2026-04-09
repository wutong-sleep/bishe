from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from ..models.models import User, Course, StudentCourse, Attendance, CheckinActivity, CheckinRequest
from ..schemas.schemas import AttendanceCreate, CheckinActivityCreate

# 公共验证函数
def validate_course(db: Session, course_id: int) -> Course:
    """验证课程是否存在"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise ValueError("课程不存在")
    return course

def validate_student(db: Session, student_id: int) -> User:
    """验证学生是否存在"""
    student = db.query(User).filter(User.id == student_id, User.role == "student").first()
    if not student:
        raise ValueError("学生不存在")
    return student

def validate_student_course(db: Session, student_id: int, course_id: int) -> StudentCourse:
    """验证学生是否选了该课程"""
    student_course = db.query(StudentCourse).filter(
        StudentCourse.student_id == student_id,
        StudentCourse.course_id == course_id
    ).first()
    if not student_course:
        raise ValueError("学生未选该课程")
    return student_course

def validate_teacher_course(db: Session, teacher_id: int, course_id: int) -> Course:
    """验证教师是否是该课程的教师"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == teacher_id
    ).first()
    if not course:
        raise ValueError("您不是该课程的教师")
    return course

# 创建考勤记录
def create_attendance(db: Session, attendance: AttendanceCreate) -> Attendance:
    # 验证课程和学生
    validate_course(db, attendance.course_id)
    validate_student(db, attendance.student_id)
    validate_student_course(db, attendance.student_id, attendance.course_id)
    
    # 检查是否已经有当天的考勤记录
    existing_attendance = db.query(Attendance).filter(
        Attendance.course_id == attendance.course_id,
        Attendance.student_id == attendance.student_id,
        Attendance.attendance_date == attendance.attendance_date
    ).first()
    
    if existing_attendance:
        # 更新现有考勤记录
        existing_attendance.status = attendance.status
        if hasattr(attendance, 'checkin_activity_id'):
            existing_attendance.checkin_activity_id = attendance.checkin_activity_id
        db.commit()
        db.refresh(existing_attendance)
        return existing_attendance
    else:
        # 创建新的考勤记录
        db_attendance = Attendance(
            course_id=attendance.course_id,
            student_id=attendance.student_id,
            checkin_activity_id=getattr(attendance, 'checkin_activity_id', None),
            attendance_date=attendance.attendance_date,
            status=attendance.status
        )
        db.add(db_attendance)
        db.commit()
        db.refresh(db_attendance)
        return db_attendance

# 获取课程的考勤记录
def get_attendances_by_course(db: Session, course_id: int, attendance_date: Optional[date] = None) -> List[Attendance]:
    query = db.query(Attendance).filter(Attendance.course_id == course_id)
    if attendance_date:
        query = query.filter(Attendance.attendance_date == attendance_date)
    return query.all()

# 获取学生的考勤记录
def get_attendances_by_student(db: Session, student_id: int, course_id: Optional[int] = None, attendance_date: Optional[date] = None) -> List[Attendance]:
    query = db.query(Attendance).filter(Attendance.student_id == student_id)
    if course_id:
        query = query.filter(Attendance.course_id == course_id)
    if attendance_date:
        query = query.filter(Attendance.attendance_date == attendance_date)
    # 按日期降序、课程ID排序，确保结果有序
    return query.order_by(Attendance.attendance_date.desc(), Attendance.course_id).all()

# 获取考勤记录通过ID
def get_attendance_by_id(db: Session, attendance_id: int) -> Optional[Attendance]:
    return db.query(Attendance).filter(Attendance.id == attendance_id).first()

# 更新考勤记录
def update_attendance(db: Session, attendance_id: int, status: str) -> Optional[Attendance]:
    db_attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not db_attendance:
        return None
    
    db_attendance.status = status
    db.commit()
    db.refresh(db_attendance)
    return db_attendance

# 删除考勤记录
def delete_attendance(db: Session, attendance_id: int) -> bool:
    db_attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not db_attendance:
        return False
    
    db.delete(db_attendance)
    db.commit()
    return True

# 获取学生当天的考勤状态
def get_student_today_attendance(db: Session, student_id: int, course_id: int) -> Optional[Attendance]:
    today = date.today()
    return db.query(Attendance).filter(
        Attendance.course_id == course_id,
        Attendance.student_id == student_id,
        Attendance.attendance_date == today
    ).first()

# 创建打卡活动（教师发起打卡）
def create_checkin_activity(db: Session, activity: CheckinActivityCreate, teacher_id: int) -> CheckinActivity:
    # 验证课程和教师
    validate_course(db, activity.course_id)
    validate_teacher_course(db, teacher_id, activity.course_id)
    
    # 检查时间范围是否有效
    if activity.start_time >= activity.end_time:
        raise ValueError("结束时间必须晚于开始时间")
    
    # 检查是否已有活跃的打卡活动
    from datetime import datetime
    now = datetime.now()
    print(f"检查课程 {activity.course_id} 的活跃签到活动，当前时间: {now}")
    
    # 简化检查条件，只检查状态为active的活动
    existing_active_activity = db.query(CheckinActivity).filter(
        CheckinActivity.course_id == activity.course_id,
        CheckinActivity.status == "active"
    ).first()
    
    print(f"找到的活跃活动: {existing_active_activity.id if existing_active_activity else None}")
    
    if existing_active_activity:
        raise ValueError("该课程已有活跃的签到活动，请先结束当前签到活动")
    
    # 创建打卡活动
    print(f"创建新的签到活动，课程: {activity.course_id}, 教师: {teacher_id}")
    db_activity = CheckinActivity(
        course_id=activity.course_id,
        teacher_id=teacher_id,
        title=activity.title,
        start_time=activity.start_time,
        end_time=activity.end_time,
        status="active"
    )
    db.add(db_activity)
    db.commit()
    db.refresh(db_activity)
    print(f"新签到活动创建成功，ID: {db_activity.id}")
    return db_activity

# 获取课程的打卡活动列表
def get_checkin_activities_by_course(db: Session, course_id: int) -> List[CheckinActivity]:
    return db.query(CheckinActivity).filter(
        CheckinActivity.course_id == course_id
    ).order_by(CheckinActivity.created_at.desc()).all()

# 获取打卡活动详情
def get_checkin_activity_by_id(db: Session, activity_id: int) -> Optional[CheckinActivity]:
    return db.query(CheckinActivity).filter(CheckinActivity.id == activity_id).first()

# 结束打卡活动
def end_checkin_activity(db: Session, activity_id: int, user_id: int, is_admin: bool = False) -> CheckinActivity:
    # 获取打卡活动
    query = db.query(CheckinActivity).filter(CheckinActivity.id == activity_id)
    
    if not is_admin:
        # 非管理员只能结束自己创建的活动
        query = query.filter(CheckinActivity.teacher_id == user_id)
    
    activity = query.first()
    
    if not activity:
        raise ValueError("打卡活动不存在或您没有权限操作")
    
    # 更新状态为已结束
    activity.status = "ended"
    db.commit()
    db.refresh(activity)
    
    # 为未签到的学生生成缺勤记录
    from datetime import date
    today = date.today()
    
    # 获取课程的所有学生
    students = db.query(User).join(
        StudentCourse, User.id == StudentCourse.student_id
    ).filter(
        StudentCourse.course_id == activity.course_id,
        User.role == "student"
    ).all()
    
    # 为每个学生检查是否已经签到
    for student in students:
        # 检查是否已经在该活动中签到
        existing_attendance = db.query(Attendance).filter(
            Attendance.course_id == activity.course_id,
            Attendance.student_id == student.id,
            Attendance.checkin_activity_id == activity.id
        ).first()
        
        if not existing_attendance:
            # 生成缺勤记录
            db_attendance = Attendance(
                course_id=activity.course_id,
                student_id=student.id,
                checkin_activity_id=activity.id,
                attendance_date=today,
                status="absent"
            )
            db.add(db_attendance)
    
    db.commit()
    return activity

# 获取课程当前活跃的打卡活动
def get_active_checkin_activity(db: Session, course_id: int) -> Optional[CheckinActivity]:
    # 简化检查条件，只检查状态为active的活动
    return db.query(CheckinActivity).filter(
        CheckinActivity.course_id == course_id,
        CheckinActivity.status == "active"
    ).first()

# 学生签到（关联到打卡活动）
def student_checkin_with_activity(db: Session, student_id: int, course_id: int) -> Attendance:
    # 验证课程和学生
    validate_course(db, course_id)
    validate_student(db, student_id)
    validate_student_course(db, student_id, course_id)
    
    # 检查是否有活跃的打卡活动
    active_activity = get_active_checkin_activity(db, course_id)
    if not active_activity:
        raise ValueError("当前没有活跃的打卡活动")
    
    # 获取今天的日期
    today = date.today()
    
    # 检查是否已经在当前活跃的打卡活动中签到
    existing_attendance = db.query(Attendance).filter(
        Attendance.course_id == course_id,
        Attendance.student_id == student_id,
        Attendance.checkin_activity_id == active_activity.id
    ).first()
    
    if existing_attendance:
        # 如果已经在当前活动中签到，返回现有记录
        return existing_attendance
    else:
        # 创建新的考勤记录，记录每一次签到
        db_attendance = Attendance(
            course_id=course_id,
            student_id=student_id,
            checkin_activity_id=active_activity.id,
            attendance_date=today,
            status="present"
        )
        db.add(db_attendance)
        db.commit()
        db.refresh(db_attendance)
        return db_attendance

# 创建补卡申请
def create_checkin_request(db: Session, student_id: int, course_id: int, request_date: date, request_time: str, reason: str, checkin_activity_id: Optional[int] = None) -> CheckinRequest:
    # 验证课程和学生
    validate_course(db, course_id)
    validate_student(db, student_id)
    validate_student_course(db, student_id, course_id)
    
    # 创建补卡申请
    db_request = CheckinRequest(
        student_id=student_id,
        course_id=course_id,
        checkin_activity_id=checkin_activity_id,
        date=request_date,
        time=request_time,
        reason=reason,
        status="pending"
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

# 获取学生的补卡申请列表
def get_checkin_requests_by_student(db: Session, student_id: int) -> List[CheckinRequest]:
    return db.query(CheckinRequest).filter(
        CheckinRequest.student_id == student_id
    ).order_by(CheckinRequest.created_at.desc()).all()

# 获取课程的补卡申请列表（所有状态）
def get_checkin_requests_by_course(db: Session, course_id: int) -> List[CheckinRequest]:
    return db.query(CheckinRequest).filter(
        CheckinRequest.course_id == course_id
    ).order_by(CheckinRequest.created_at.desc()).all()

# 审批补卡申请
def approve_checkin_request(db: Session, request_id: int, user_id: int, status: str, is_admin: bool = False) -> CheckinRequest:
    # 获取补卡申请
    request = db.query(CheckinRequest).filter(
        CheckinRequest.id == request_id
    ).first()
    
    if not request:
        raise ValueError("补卡申请不存在")
    
    if request.status != "pending":
        raise ValueError("该申请已处理，不能重复审批")
    
    if not is_admin:
        # 非管理员需要验证是否是该课程的教师
        validate_teacher_course(db, user_id, request.course_id)
    
    # 更新申请状态
    request.status = status
    request.teacher_id = teacher_id
    db.commit()
    db.refresh(request)
    
    # 如果审批通过，创建或更新考勤记录
    if status == "approved":
        # 检查是否已经存在该日期的考勤记录
        existing_attendance = db.query(Attendance).filter(
            Attendance.course_id == request.course_id,
            Attendance.student_id == request.student_id,
            Attendance.attendance_date == request.date
        ).first()
        
        if existing_attendance:
            # 更新现有考勤记录的状态为出勤
            existing_attendance.status = "present"
        else:
            # 创建新的考勤记录
            db_attendance = Attendance(
                course_id=request.course_id,
                student_id=request.student_id,
                attendance_date=request.date,
                status="present"
            )
            db.add(db_attendance)
        
        db.commit()
    
    return request
