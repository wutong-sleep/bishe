from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from ..models.models import LeaveApplication, Course, StudentCourse, User
from ..schemas.schemas import LeaveApplicationCreate

# 创建请假申请
def create_leave_application(db: Session, leave_application: LeaveApplicationCreate) -> LeaveApplication:
    # 检查课程是否存在
    course = db.query(Course).filter(Course.id == leave_application.course_id).first()
    if not course:
        raise ValueError("课程不存在")
    
    # 检查学生是否存在
    if not db.query(User).filter(User.id == leave_application.student_id, User.role == "student").first():
        raise ValueError("学生不存在")
    
    # 检查学生是否选了该课程
    if not db.query(StudentCourse).filter(
        StudentCourse.student_id == leave_application.student_id,
        StudentCourse.course_id == leave_application.course_id
    ).first():
        raise ValueError("学生未选该课程")
    
    # 检查日期是否有效
    if leave_application.start_date > leave_application.end_date:
        raise ValueError("开始日期不能晚于结束日期")
    
    # 创建请假申请
    db_leave_application = LeaveApplication(
        student_id=leave_application.student_id,
        course_id=leave_application.course_id,
        start_date=leave_application.start_date,
        end_date=leave_application.end_date,
        reason=leave_application.reason,
        status="pending",
        teacher_id=course.teacher_id
    )
    db.add(db_leave_application)
    db.commit()
    db.refresh(db_leave_application)
    return db_leave_application

# 获取学生的请假申请
def get_leave_applications_by_student(db: Session, student_id: int) -> List[LeaveApplication]:
    return db.query(LeaveApplication).filter(LeaveApplication.student_id == student_id).all()

# 获取教师的请假申请（所有状态）
def get_leave_applications_for_teacher(db: Session, teacher_id: int) -> List[LeaveApplication]:
    return db.query(LeaveApplication).filter(
        LeaveApplication.teacher_id == teacher_id
    ).order_by(LeaveApplication.created_at.desc()).all()

# 获取请假申请通过ID
def get_leave_application_by_id(db: Session, leave_application_id: int) -> Optional[LeaveApplication]:
    return db.query(LeaveApplication).filter(LeaveApplication.id == leave_application_id).first()

# 审批请假申请
def approve_leave_application(db: Session, leave_application_id: int, status: str, user_id: int, is_admin: bool = False) -> Optional[LeaveApplication]:
    query = db.query(LeaveApplication).filter(LeaveApplication.id == leave_application_id)
    
    if not is_admin:
        # 非管理员只能审批自己课程的请假
        query = query.filter(LeaveApplication.teacher_id == user_id)
    
    db_leave_application = query.first()
    if not db_leave_application:
        return None
    
    # 只有待审批的申请可以审批
    if db_leave_application.status != "pending":
        raise ValueError("该申请已经审批过")
    
    # 更新状态
    db_leave_application.status = status
    db.commit()
    db.refresh(db_leave_application)
    
    # 如果批准，更新考勤记录
    if status == "approved":
        from ..services.attendance_service import create_attendance
        from ..schemas.schemas import AttendanceCreate
        
        # 遍历请假期间的每一天
        current_date = db_leave_application.start_date
        while current_date <= db_leave_application.end_date:
            # 创建考勤记录，状态为excused
            attendance = AttendanceCreate(
                course_id=db_leave_application.course_id,
                student_id=db_leave_application.student_id,
                attendance_date=current_date,
                status="excused"
            )
            try:
                create_attendance(db, attendance)
            except ValueError:
                # 忽略错误，继续处理下一天
                pass
            
            # 增加一天
            current_date = date(current_date.year, current_date.month, current_date.day + 1)
    
    return db_leave_application

# 删除请假申请
def delete_leave_application(db: Session, leave_application_id: int, student_id: int) -> bool:
    db_leave_application = db.query(LeaveApplication).filter(
        LeaveApplication.id == leave_application_id,
        LeaveApplication.student_id == student_id,
        LeaveApplication.status == "pending"
    ).first()
    if not db_leave_application:
        return False
    
    db.delete(db_leave_application)
    db.commit()
    return True
