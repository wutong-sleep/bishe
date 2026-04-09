from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.models import Course, StudentCourse, User
from ..schemas.schemas import CourseCreate

# 创建课程
def create_course(db: Session, course: CourseCreate) -> Course:
    # 检查课程代码是否已存在
    if db.query(Course).filter(Course.course_code == course.course_code).first():
        raise ValueError("课程代码已存在")

    # 检查教师是否存在
    if not db.query(User).filter(User.id == course.teacher_id, User.role == "teacher").first():
        raise ValueError("教师不存在")

    # 创建课程
    db_course = Course(
        course_name=course.course_name,
        course_code=course.course_code,
        teacher_id=course.teacher_id,
        credit=course.credit,
        class_time=course.class_time,
        class_room=course.class_room,
        class_id=course.class_id,
        course_category=course.course_category,
        week_number=course.week_number,
        class_day=course.class_day,
        class_period=course.class_period,
        image_url=course.image_url
    )
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

# 获取课程列表
def get_courses(db: Session, skip: int = 0, limit: int = 100) -> List[Course]:
    return db.query(Course).offset(skip).limit(limit).all()

# 获取课程通过ID
def get_course_by_id(db: Session, course_id: int) -> Optional[Course]:
    return db.query(Course).filter(Course.id == course_id).first()

# 获取教师的课程
def get_courses_by_teacher(db: Session, teacher_id: int) -> List[Course]:
    return db.query(Course).filter(Course.teacher_id == teacher_id).all()

# 更新课程
def update_course(db: Session, course_id: int, course: CourseCreate) -> Optional[Course]:
    db_course = db.query(Course).filter(Course.id == course_id).first()
    if not db_course:
        return None
    
    # 检查课程代码是否已存在（如果修改了课程代码）
    if course.course_code != db_course.course_code:
        if db.query(Course).filter(Course.course_code == course.course_code).first():
            raise ValueError("课程代码已存在")
    
    # 检查教师是否存在
    if not db.query(User).filter(User.id == course.teacher_id, User.role == "teacher").first():
        raise ValueError("教师不存在")
    
    # 更新课程信息
    for key, value in course.model_dump().items():
        setattr(db_course, key, value)
    
    db.commit()
    db.refresh(db_course)
    return db_course

# 删除课程
def delete_course(db: Session, course_id: int) -> bool:
    db_course = db.query(Course).filter(Course.id == course_id).first()
    if not db_course:
        return False
    
    # 删除相关的学生课程关联
    db.query(StudentCourse).filter(StudentCourse.course_id == course_id).delete()
    
    # 删除课程
    db.delete(db_course)
    db.commit()
    return True

# 学生选课
def enroll_student(db: Session, student_id: int, course_id: int) -> StudentCourse:
    # 检查学生是否存在
    if not db.query(User).filter(User.id == student_id, User.role == "student").first():
        raise ValueError("学生不存在")
    
    # 检查课程是否存在
    if not db.query(Course).filter(Course.id == course_id).first():
        raise ValueError("课程不存在")
    
    # 检查是否已经选课
    if db.query(StudentCourse).filter(
        StudentCourse.student_id == student_id,
        StudentCourse.course_id == course_id
    ).first():
        raise ValueError("已经选过该课程")
    
    # 创建学生课程关联
    db_student_course = StudentCourse(
        student_id=student_id,
        course_id=course_id
    )
    db.add(db_student_course)
    db.commit()
    db.refresh(db_student_course)
    return db_student_course

# 获取学生的课程
def get_student_courses(db: Session, student_id: int) -> List[Course]:
    return db.query(Course).join(StudentCourse).filter(
        StudentCourse.student_id == student_id
    ).all()

# 学生退课
def drop_course(db: Session, student_id: int, course_id: int) -> bool:
    db_student_course = db.query(StudentCourse).filter(
        StudentCourse.student_id == student_id,
        StudentCourse.course_id == course_id
    ).first()
    if not db_student_course:
        return False
    
    db.delete(db_student_course)
    db.commit()
    return True

# 获取课程的学生列表
def get_course_students(db: Session, course_id: int) -> List[User]:
    return db.query(User).join(StudentCourse).filter(
        StudentCourse.course_id == course_id,
        User.role == "student"
    ).all()
