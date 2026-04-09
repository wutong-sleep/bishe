from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from ..models.models import User, OperationLog, SystemNotice, Course, StudentCourse, Attendance, CheckinActivity, CheckinRequest, LeaveApplication
from ..schemas.schemas import UserCreate, SystemNoticeCreate
from ..security.security import get_password_hash, verify_password, validate_password_strength

# 创建用户（管理员）
def create_system_user(db: Session, user: UserCreate) -> User:
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == user.username).first():
        raise ValueError("用户名已存在")
    
    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user.email).first():
        raise ValueError("邮箱已存在")
    
    # 检查教师工号是否已存在（如果是教师角色）
    if user.teacher_id and db.query(User).filter(User.teacher_id == user.teacher_id).first():
        raise ValueError("教师工号已存在")
    
    # 检查学号是否已存在（如果是学生角色）
    if user.student_id and db.query(User).filter(User.student_id == user.student_id).first():
        raise ValueError("学号已存在")
    
    # 创建用户
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        role=user.role,
        name=user.name,
        phone=user.phone,
        gender=user.gender,
        student_id=user.student_id,
        teacher_id=user.teacher_id,
        grade=user.grade,
        major=user.major,
        class_name=user.class_name,
        title=user.title,
        photo=user.photo,
        status="active"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# 获取用户列表
def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    return db.query(User).offset(skip).limit(limit).all()

# 获取用户通过ID
def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()

# 更新用户信息
def update_user(db: Session, user_id: int, user_data: dict) -> Optional[User]:
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return None
    
    # 检查用户名是否已存在
    if "username" in user_data and user_data["username"] != db_user.username:
        if db.query(User).filter(User.username == user_data["username"]).first():
            raise ValueError("用户名已存在")
    
    # 检查邮箱是否已存在
    if "email" in user_data and user_data["email"] != db_user.email:
        if db.query(User).filter(User.email == user_data["email"]).first():
            raise ValueError("邮箱已存在")
    
    # 检查密码强度和上一次密码
    if "password" in user_data and user_data["password"]:
        if not validate_password_strength(user_data["password"]):
            raise ValueError("密码强度不足，需要包含大小写字母、数字和特殊字符，长度至少8位")
        # 检查是否与当前密码相同
        if verify_password(user_data["password"], db_user.password_hash):
            raise ValueError("新密码不能与当前密码相同")
        # 检查是否与上一次密码相同
        if db_user.previous_password_hash and verify_password(user_data["password"], db_user.previous_password_hash):
            raise ValueError("新密码不能与上一次密码相同")
        # 保存上一次密码
        db_user.previous_password_hash = db_user.password_hash
    
    # 更新用户信息
    for key, value in user_data.items():
        if key == "password":
            # 如果更新密码，需要加密
            db_user.password_hash = get_password_hash(value)
        else:
            setattr(db_user, key, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

# 删除用户
def delete_user(db: Session, user_id: int) -> bool:
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return False
    
    # 不能删除自己
    if db_user.id == 1:  # 假设ID为1的用户是超级管理员
        raise ValueError("不能删除超级管理员")
    
    db.delete(db_user)
    db.commit()
    return True

# 记录操作日志
def log_operation(db: Session, user_id: int, action: str, ip_address: str) -> OperationLog:
    db_log = OperationLog(
        user_id=user_id,
        action=action,
        ip_address=ip_address
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

# 获取操作日志
def get_operation_logs(db: Session, skip: int = 0, limit: int = 100) -> List[OperationLog]:
    return db.query(OperationLog).order_by(OperationLog.created_at.desc()).offset(skip).limit(limit).all()

# 获取用户的操作日志
def get_user_operation_logs(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[OperationLog]:
    return db.query(OperationLog).filter(
        OperationLog.user_id == user_id
    ).order_by(OperationLog.created_at.desc()).offset(skip).limit(limit).all()

# ==================== 数据备份恢复 ====================

# 导出数据库
def export_database(db: Session) -> Dict:
    data = {
        'users': [],
        'courses': [],
        'student_courses': [],
        'attendance': [],
        'checkin_activities': [],
        'checkin_requests': [],
        'leave_applications': [],
        'operation_logs': [],
        'system_notices': []
    }
    
    # 导出用户
    for user in db.query(User).all():
        data['users'].append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'password_hash': user.password_hash,
            'role': user.role,
            'name': user.name,
            'phone': user.phone,
            'status': user.status,
            'created_at': str(user.created_at) if user.created_at else None
        })
    
    # 导出课程
    for course in db.query(Course).all():
        data['courses'].append({
            'id': course.id,
            'course_name': course.course_name,
            'course_code': course.course_code,
            'teacher_id': course.teacher_id,
            'created_at': str(course.created_at) if course.created_at else None
        })
    
    # 导出学生课程关联
    for sc in db.query(StudentCourse).all():
        data['student_courses'].append({
            'student_id': sc.student_id,
            'course_id': sc.course_id
        })
    
    # 导出考勤记录
    for att in db.query(Attendance).all():
        data['attendance'].append({
            'id': att.id,
            'student_id': att.student_id,
            'course_id': att.course_id,
            'status': att.status,
            'attendance_date': str(att.attendance_date) if att.attendance_date else None,
            'checkin_activity_id': att.checkin_activity_id,
            'created_at': str(att.created_at) if att.created_at else None
        })
    
    # 导出签到活动
    for activity in db.query(CheckinActivity).all():
        data['checkin_activities'].append({
            'id': activity.id,
            'course_id': activity.course_id,
            'start_time': str(activity.start_time) if activity.start_time else None,
            'end_time': str(activity.end_time) if activity.end_time else None,
            'created_at': str(activity.created_at) if activity.created_at else None
        })
    
    # 导出补卡申请
    for req in db.query(CheckinRequest).all():
        data['checkin_requests'].append({
            'id': req.id,
            'student_id': req.student_id,
            'course_id': req.course_id,
            'checkin_activity_id': req.checkin_activity_id,
            'date': str(req.date) if req.date else None,
            'time': str(req.time) if req.time else None,
            'reason': req.reason,
            'status': req.status,
            'teacher_id': req.teacher_id,
            'created_at': str(req.created_at) if req.created_at else None,
            'updated_at': str(req.updated_at) if req.updated_at else None
        })
    
    # 导出请假申请
    for leave in db.query(LeaveApplication).all():
        data['leave_applications'].append({
            'id': leave.id,
            'student_id': leave.student_id,
            'teacher_id': leave.teacher_id,
            'start_date': str(leave.start_date) if leave.start_date else None,
            'end_date': str(leave.end_date) if leave.end_date else None,
            'reason': leave.reason,
            'status': leave.status,
            'created_at': str(leave.created_at) if leave.created_at else None,
            'updated_at': str(leave.updated_at) if leave.updated_at else None
        })
    
    # 导出操作日志
    for log in db.query(OperationLog).all():
        data['operation_logs'].append({
            'id': log.id,
            'user_id': log.user_id,
            'action': log.action,
            'ip_address': log.ip_address,
            'created_at': str(log.created_at) if log.created_at else None
        })
    
    # 导出系统公告
    for notice in db.query(SystemNotice).all():
        data['system_notices'].append({
            'id': notice.id,
            'title': notice.title,
            'content': notice.content,
            'author_id': notice.author_id,
            'created_at': str(notice.created_at) if notice.created_at else None
        })
    
    return data

# 导入数据库
def import_database(db: Session, data: Dict) -> str:
    counts = {}
    
    # 导入用户（跳过已存在的）
    if 'users' in data:
        counts['users'] = 0
        for user_data in data['users']:
            if not db.query(User).filter(User.id == user_data['id']).first():
                user = User(
                    id=user_data['id'],
                    username=user_data['username'],
                    email=user_data['email'],
                    password_hash=user_data['password_hash'],
                    role=user_data['role'],
                    name=user_data['name'],
                    phone=user_data.get('phone'),
                    status=user_data.get('status', 'active')
                )
                db.add(user)
                counts['users'] += 1
    
    # 导入课程
    if 'courses' in data:
        counts['courses'] = 0
        for course_data in data['courses']:
            if not db.query(Course).filter(Course.id == course_data['id']).first():
                course = Course(
                    id=course_data['id'],
                    course_name=course_data['course_name'],
                    course_code=course_data['course_code'],
                    teacher_id=course_data['teacher_id']
                )
                db.add(course)
                counts['courses'] += 1
    
    # 导入学生课程关联
    if 'student_courses' in data:
        counts['student_courses'] = 0
        for sc_data in data['student_courses']:
            existing = db.query(StudentCourse).filter(
                StudentCourse.student_id == sc_data['student_id'],
                StudentCourse.course_id == sc_data['course_id']
            ).first()
            if not existing:
                sc = StudentCourse(
                    student_id=sc_data['student_id'],
                    course_id=sc_data['course_id']
                )
                db.add(sc)
                counts['student_courses'] += 1
    
    db.commit()
    
    return f"用户:{counts.get('users', 0)}, 课程:{counts.get('courses', 0)}, 关联:{counts.get('student_courses', 0)}"

# ==================== 系统公告管理 ====================

# 创建公告
def create_notice(db: Session, notice: SystemNoticeCreate, author_id: int) -> SystemNotice:
    db_notice = SystemNotice(
        title=notice.title,
        content=notice.content,
        author_id=author_id
    )
    db.add(db_notice)
    db.commit()
    db.refresh(db_notice)
    return db_notice

# 获取公告列表
def get_notices(db: Session, skip: int = 0, limit: int = 100) -> List[SystemNotice]:
    return db.query(SystemNotice).order_by(SystemNotice.created_at.desc()).offset(skip).limit(limit).all()

# 更新公告
def update_notice(db: Session, notice_id: int, notice_data: dict) -> Optional[SystemNotice]:
    db_notice = db.query(SystemNotice).filter(SystemNotice.id == notice_id).first()
    if not db_notice:
        return None
    
    for key, value in notice_data.items():
        if hasattr(db_notice, key):
            setattr(db_notice, key, value)
    
    db.commit()
    db.refresh(db_notice)
    return db_notice

# 删除公告
def delete_notice(db: Session, notice_id: int) -> bool:
    db_notice = db.query(SystemNotice).filter(SystemNotice.id == notice_id).first()
    if not db_notice:
        return False
    
    db.delete(db_notice)
    db.commit()
    return True
