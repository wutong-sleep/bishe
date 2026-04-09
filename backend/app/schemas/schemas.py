from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import date, datetime
from enum import Enum
import re
import html

def sanitize_xss(value: str) -> str:
    if not value:
        return value
    sanitized = html.escape(str(value))
    dangerous_patterns = [
        r'<script.*?>.*?</script>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe.*?>.*?</iframe>',
        r'<object.*?>.*?</object>',
        r'<embed.*?>',
        r'<link.*?>',
        r'<style.*?>.*?</style>',
    ]
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE | re.DOTALL)
    return sanitized

def sanitize_dict(data: dict) -> dict:
    if not data:
        return data
    result = {}
    for key, value in data.items():
        if isinstance(value, str):
            result[key] = sanitize_xss(value)
        elif isinstance(value, dict):
            result[key] = sanitize_dict(value)
        elif isinstance(value, list):
            result[key] = [sanitize_xss(item) if isinstance(item, str) else item for item in value]
        else:
            result[key] = value
    return result

class RoleEnum(str, Enum):
    teacher = "teacher"
    student = "student"
    admin = "admin"

# 考勤状态枚举
class AttendanceStatusEnum(str, Enum):
    present = "present"
    absent = "absent"
    late = "late"
    excused = "excused"

# 请假状态枚举
class LeaveStatusEnum(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

# 用户基础模型
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=50)
    phone: Optional[str] = None
    status: Optional[str] = "pending"
    gender: Optional[str] = None
    student_id: Optional[str] = None
    teacher_id: Optional[str] = None
    grade: Optional[str] = None
    major: Optional[str] = None
    class_name: Optional[str] = None
    title: Optional[str] = None
    photo: Optional[str] = None

    @field_validator('username', 'name', 'phone', 'gender', 'student_id', 'teacher_id', 'grade', 'major', 'class_name', 'title', 'photo')
    @classmethod
    def sanitize_string_fields(cls, v):
        if isinstance(v, str):
            return sanitize_xss(v)
        return v

# 用户创建模型
class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    role: RoleEnum

# 用户注册模型
class UserRegister(BaseModel):
    role: RoleEnum
    name: str = Field(..., min_length=1, max_length=50)
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")
    email: EmailStr = Field(..., pattern=r"^[1-9]\d{4,}@qq\.com$")
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    verification_code: str = Field(..., min_length=6, max_length=6)

    @field_validator('username', 'name', 'phone')
    @classmethod
    def sanitize_string_fields(cls, v):
        if isinstance(v, str):
            return sanitize_xss(v)
        return v

# 用户响应模型
class User(UserBase):
    id: int
    role: RoleEnum
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 登录请求模型
class LoginRequest(BaseModel):
    role: RoleEnum
    username: str
    email: EmailStr
    password: str

# 登录响应模型
class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: User

# 课程基础模型
class CourseBase(BaseModel):
    course_name: str = Field(..., min_length=1, max_length=100)
    course_code: str = Field(..., min_length=1, max_length=20)
    teacher_id: int
    credit: float = Field(..., gt=0)
    class_time: str = Field(..., min_length=1, max_length=200)
    class_room: str = Field(..., min_length=1, max_length=50)
    class_id: int = None
    course_category: str = None
    week_number: int = None
    class_day: str = None
    class_period: str = None
    image_url: str = None

    @field_validator('course_name', 'course_code', 'class_time', 'class_room', 'course_category', 'class_day', 'class_period', 'image_url')
    @classmethod
    def sanitize_string_fields(cls, v):
        if isinstance(v, str):
            return sanitize_xss(v)
        return v

# 课程创建模型
class CourseCreate(CourseBase):
    pass

# 课程响应模型
class Course(CourseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 学生课程关联模型
class StudentCourseBase(BaseModel):
    student_id: int
    course_id: int

# 学生课程创建模型
class StudentCourseCreate(StudentCourseBase):
    pass

# 学生课程响应模型
class StudentCourse(StudentCourseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 打卡活动基础模型
class CheckinActivityBase(BaseModel):
    course_id: int
    title: str = Field(..., min_length=1, max_length=100)
    start_time: datetime
    end_time: datetime

    @field_validator('title')
    @classmethod
    def sanitize_string_fields(cls, v):
        if isinstance(v, str):
            return sanitize_xss(v)
        return v

# 打卡活动创建模型
class CheckinActivityCreate(CheckinActivityBase):
    pass

# 打卡活动响应模型
class CheckinActivity(CheckinActivityBase):
    id: int
    teacher_id: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 考勤基础模型
class AttendanceBase(BaseModel):
    course_id: int
    student_id: int
    checkin_activity_id: Optional[int] = None
    attendance_date: date
    status: AttendanceStatusEnum

# 考勤创建模型
class AttendanceCreate(AttendanceBase):
    pass

# 考勤响应模型
class Attendance(AttendanceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 请假申请基础模型
class LeaveApplicationBase(BaseModel):
    student_id: int
    course_id: int
    start_date: date
    end_date: date
    reason: str = Field(..., min_length=1)

    @field_validator('reason')
    @classmethod
    def sanitize_string_fields(cls, v):
        if isinstance(v, str):
            return sanitize_xss(v)
        return v

# 请假申请创建模型
class LeaveApplicationCreate(LeaveApplicationBase):
    pass

# 请假申请响应模型
class LeaveApplication(LeaveApplicationBase):
    id: int
    status: LeaveStatusEnum
    teacher_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 请假申请审批模型
class LeaveApplicationApprove(BaseModel):
    status: LeaveStatusEnum

# 操作日志响应模型
class OperationLog(BaseModel):
    id: int
    user_id: int
    action: str
    ip_address: str
    created_at: datetime

    class Config:
        from_attributes = True

# 统计分析响应模型
class AttendanceStats(BaseModel):
    total_classes: int
    present_count: int
    absent_count: int
    late_count: int
    excused_count: int
    attendance_rate: float

# API响应基础模型
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None

# 系统公告基础模型
class SystemNoticeBase(BaseModel):
    title: str
    content: str

    @field_validator('title', 'content')
    @classmethod
    def sanitize_string_fields(cls, v):
        if isinstance(v, str):
            return sanitize_xss(v)
        return v

# 系统公告创建模型
class SystemNoticeCreate(SystemNoticeBase):
    pass

# 系统公告响应模型
class SystemNotice(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 班级基础模型
class ClassBase(BaseModel):
    banji: str
    renshu: str
    banzhuren: str
    lianxidianhua: str
    banjiweizhi: str

# 班级创建模型
class ClassCreate(ClassBase):
    pass

# 班级响应模型
class Class(ClassBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 考勤提醒基础模型
class AttendanceReminderBase(BaseModel):
    tongzhibiaoti: str
    tongzhineirong: str
    tongzhiriqi: date
    xuehao: str
    xingming: str
    shouji: str

# 考勤提醒创建模型
class AttendanceReminderCreate(AttendanceReminderBase):
    pass

# 考勤提醒响应模型
class AttendanceReminder(AttendanceReminderBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 签到记录基础模型
class CheckinRecordBase(BaseModel):
    kechengmingcheng: str
    qiandaomingcheng: str
    qiandaotupian: Optional[str] = None
    qiandaoshijian: datetime
    jiaoshigonghao: str
    qiandaobeizhu: Optional[str] = None
    xuehao: str
    banji: str
    shhf: Optional[str] = None

# 签到记录创建模型
class CheckinRecordCreate(CheckinRecordBase):
    pass

# 签到记录响应模型
class CheckinRecord(CheckinRecordBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# 补卡申请基础模型
class CheckinRequestBase(BaseModel):
    course_id: int
    checkin_activity_id: Optional[int] = None
    date: date
    time: str
    reason: str

# 补卡申请创建模型
class CheckinRequestCreate(CheckinRequestBase):
    pass

# 补卡申请响应模型
class CheckinRequest(CheckinRequestBase):
    id: int
    student_id: int
    student_name: Optional[str] = None
    status: str
    teacher_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# 补卡申请审批模型
class CheckinRequestApprove(BaseModel):
    status: str
