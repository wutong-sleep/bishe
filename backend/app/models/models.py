from sqlalchemy import Column, Integer, String, Float, Date, Enum, Text, ForeignKey, TIMESTAMP, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from ..database import Base
import enum

# 定义角色枚举
class RoleEnum(str, enum.Enum):
    teacher = "teacher"
    student = "student"
    admin = "admin"

# 定义考勤状态枚举
class AttendanceStatusEnum(str, enum.Enum):
    present = "present"
    absent = "absent"
    late = "late"
    excused = "excused"

# 定义请假状态枚举
class LeaveStatusEnum(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"

# 用户表
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    previous_password_hash = Column(String(255), nullable=True)  # 上一次密码哈希
    role = Column(Enum(RoleEnum), nullable=False)
    name = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=True)
    gender = Column(String(10), nullable=True)  # 性别
    student_id = Column(String(50), unique=True, nullable=True, index=True)  # 学号
    teacher_id = Column(String(50), unique=True, nullable=True, index=True)  # 教师工号
    grade = Column(String(20), nullable=True)  # 年级
    major = Column(String(100), nullable=True)  # 专业
    class_name = Column(String(100), nullable=True)  # 班级
    title = Column(String(50), nullable=True)  # 职称（教师）
    photo = Column(Text, nullable=True)  # 照片URL
    status = Column(String(20), nullable=False, default="pending")
    login_attempts = Column(Integer, default=0)  # 登录尝试次数
    locked_until = Column(DateTime, nullable=True)  # 锁定到期时间
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    courses = relationship("Course", back_populates="teacher")
    student_courses = relationship("StudentCourse", back_populates="student")
    attendances = relationship("Attendance", back_populates="student")
    leave_applications = relationship("LeaveApplication", back_populates="student", foreign_keys="LeaveApplication.student_id")
    approved_leave_applications = relationship("LeaveApplication", back_populates="teacher", foreign_keys="LeaveApplication.teacher_id")
    operation_logs = relationship("OperationLog", back_populates="user")

# 课程表
class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    course_name = Column(String(100), nullable=False)
    course_code = Column(String(20), unique=True, nullable=False, index=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    class_id = Column(Integer, ForeignKey("banji.id"), nullable=True)  # 关联班级
    course_category = Column(String(50), nullable=True)  # 课程类别（理科/文科等）
    credit = Column(Float, nullable=False)
    week_number = Column(Integer, nullable=True)  # 周次
    class_day = Column(String(10), nullable=True)  # 上课日（星期几）
    class_period = Column(String(20), nullable=True)  # 节次（第一节/第二节等）
    class_time = Column(String(200), nullable=False)
    class_room = Column(String(50), nullable=False)
    image_url = Column(Text, nullable=True)  # 课程图片
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    teacher = relationship("User", back_populates="courses")
    class_info = relationship("Class")  # 班级关联
    student_courses = relationship("StudentCourse", back_populates="course")
    attendances = relationship("Attendance", back_populates="course")
    leave_applications = relationship("LeaveApplication", back_populates="course")

# 学生课程关联表
class StudentCourse(Base):
    __tablename__ = "student_courses"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # 关系
    student = relationship("User", back_populates="student_courses")
    course = relationship("Course", back_populates="student_courses")

# 打卡活动表
class CheckinActivity(Base):
    __tablename__ = "checkin_activities"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(100), nullable=False)
    start_time = Column(TIMESTAMP, nullable=False)
    end_time = Column(TIMESTAMP, nullable=False)
    status = Column(String(20), nullable=False, default="active")  # active, ended
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    course = relationship("Course")
    teacher = relationship("User")

# 考勤表
class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    checkin_activity_id = Column(Integer, ForeignKey("checkin_activities.id"), nullable=True)
    attendance_date = Column(Date, nullable=False)
    status = Column(Enum(AttendanceStatusEnum), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    course = relationship("Course", back_populates="attendances")
    student = relationship("User", back_populates="attendances")
    checkin_activity = relationship("CheckinActivity")

# 请假申请表
class LeaveApplication(Base):
    __tablename__ = "leave_applications"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(Enum(LeaveStatusEnum), nullable=False, default=LeaveStatusEnum.pending)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    student = relationship("User", back_populates="leave_applications", foreign_keys=[student_id])
    teacher = relationship("User", back_populates="approved_leave_applications", foreign_keys=[teacher_id])
    course = relationship("Course", back_populates="leave_applications")

# 操作日志表
class OperationLog(Base):
    __tablename__ = "operation_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(255), nullable=False)
    ip_address = Column(String(50), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # 关系
    user = relationship("User", back_populates="operation_logs")

# 班级表
class Class(Base):
    __tablename__ = "banji"

    id = Column(Integer, primary_key=True, index=True)
    class_code = Column(String(50), unique=True, nullable=False, index=True)  # 班级号（时间戳自动生成）
    class_name = Column(String(200), nullable=False)  # 班级名称
    image_url = Column(Text, nullable=True)  # 班级图片
    department = Column(String(100), nullable=True)  # 所属院系
    major = Column(String(100), nullable=True)  # 所属专业
    head_teacher = Column(String(100), nullable=True)  # 班主任
    student_count = Column(Integer, default=0)  # 班级人数
    renshu = Column(String(200), nullable=False)  # 人数（兼容旧字段）
    banzhuren = Column(String(200), nullable=False)  # 班主任（兼容旧字段）
    lianxidianhua = Column(String(200), nullable=False)  # 联系电话（兼容旧字段）
    banjiweizhi = Column(String(200), nullable=False)  # 班级位置（兼容旧字段）
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    courses = relationship("Course", back_populates="class_info")

# 系统公告表
class SystemNotice(Base):
    __tablename__ = "systemnotice"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)  # 公告标题
    content = Column(Text, nullable=False)  # 公告内容
    author_id = Column(Integer, ForeignKey("users.id"))  # 发布者ID
    created_at = Column(TIMESTAMP, server_default=func.now())

# 考勤提醒表
class AttendanceReminder(Base):
    __tablename__ = "kaoqintixing"

    id = Column(Integer, primary_key=True, index=True)
    tongzhibiaoti = Column(String(200), nullable=False)  # 通知标题
    tongzhineirong = Column(Text, nullable=False)  # 通知内容
    tongzhiriqi = Column(Date, nullable=False)  # 通知日期
    xuehao = Column(String(200), nullable=False)  # 学号
    xingming = Column(String(200), nullable=False)  # 姓名
    shouji = Column(String(200), nullable=False)  # 手机
    created_at = Column(TIMESTAMP, server_default=func.now())

# 签到记录表
class CheckinRecord(Base):
    __tablename__ = "qiandaojilu"

    id = Column(Integer, primary_key=True, index=True)
    kechengmingcheng = Column(String(200), nullable=False)  # 课程名称
    qiandaomingcheng = Column(String(200), nullable=False)  # 签到名称
    qiandaotupian = Column(Text, nullable=True)  # 签到图片
    qiandaoshijian = Column(TIMESTAMP, nullable=False)  # 签到时间
    jiaoshigonghao = Column(String(200), nullable=False)  # 教师工号
    qiandaobeizhu = Column(String(200), nullable=True)  # 签到备注
    xuehao = Column(String(200), nullable=False)  # 学号
    banji = Column(String(200), nullable=False)  # 班级
    shhf = Column(Text, nullable=True)  # 回复内容
    created_at = Column(TIMESTAMP, server_default=func.now())

# 补卡申请表
class CheckinRequest(Base):
    __tablename__ = "checkin_requests"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    checkin_activity_id = Column(Integer, ForeignKey("checkin_activities.id"), nullable=True)
    date = Column(Date, nullable=False)
    time = Column(String(10), nullable=False)  # 格式: HH:MM
    reason = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")  # pending, approved, rejected
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # 关系
    student = relationship("User", foreign_keys=[student_id])
    course = relationship("Course")
    checkin_activity = relationship("CheckinActivity")
    teacher = relationship("User", foreign_keys=[teacher_id])
