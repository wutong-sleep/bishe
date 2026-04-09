from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.schemas import Course, CourseCreate, StudentCourse, StudentCourseCreate, APIResponse, User
from ..services.course_service import (
    create_course,
    get_courses,
    get_course_by_id,
    get_courses_by_teacher,
    update_course,
    delete_course,
    enroll_student,
    get_student_courses,
    drop_course,
    get_course_students
)
from .dependencies import get_current_admin, get_current_teacher, get_current_student, get_current_active_user
from ..models.models import User as UserModel

router = APIRouter(prefix="/api/courses", tags=["courses"])

# 创建课程（管理员）
@router.post("", response_model=Course)
async def create_new_course(
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        db_course = create_course(db, course)
        return db_course
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 获取课程列表
@router.get("", response_model=List[Course])
async def get_all_courses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    courses = get_courses(db, skip=skip, limit=limit)
    return courses

# 获取当前教师的课程
@router.get("/teacher/me", response_model=List[Course])
async def get_my_teacher_courses(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_teacher)
):
    courses = get_courses_by_teacher(db, current_user.id)
    return courses

# 获取教师的课程
@router.get("/teacher/{teacher_id}", response_model=List[Course])
async def get_teacher_courses(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    # 只有教师自己或管理员可以查看
    if current_user.role != "admin" and current_user.id != teacher_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    courses = get_courses_by_teacher(db, teacher_id)
    return courses

# 获取当前学生的课程
@router.get("/student/me", response_model=List[Course])
async def get_my_courses(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_student)
):
    courses = get_student_courses(db, current_user.id)
    return courses

# 获取学生的课程
@router.get("/student/{student_id}", response_model=List[Course])
async def get_student_course_list(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    # 只有学生自己或管理员可以查看
    if current_user.role != "admin" and current_user.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    courses = get_student_courses(db, student_id)
    return courses

# 学生退课
@router.delete("/drop/{student_id}/{course_id}", response_model=APIResponse)
async def drop_from_course(
    student_id: int,
    course_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    success = drop_course(db, student_id, course_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="选课记录不存在"
        )
    return APIResponse(
        success=True,
        message="退课成功"
    )

# 获取课程的学生列表（教师或管理员）
@router.get("/{course_id}/student-list", response_model=List[User])
async def get_course_students_list(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以查看
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 检查课程是否存在
    course = get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    
    # 非管理员需要验证是否是该课程的教师
    if current_user.role != "admin":
        if course.teacher_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足，只能查看自己的课程"
            )
    
    # 获取课程的学生列表
    students = get_course_students(db, course_id)
    return students

# 获取课程详情
@router.get("/{course_id}", response_model=Course)
async def get_course_detail(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    course = get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    return course

# 更新课程（管理员）
@router.put("/{course_id}", response_model=Course)
async def update_existing_course(
    course_id: int,
    course: CourseCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        db_course = update_course(db, course_id, course)
        if not db_course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="课程不存在"
            )
        return db_course
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 删除课程（管理员）
@router.delete("/{course_id}", response_model=APIResponse)
async def delete_existing_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    success = delete_course(db, course_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    return APIResponse(
        success=True,
        message="课程删除成功"
    )

# 学生选课
@router.post("/enroll", response_model=StudentCourse)
async def enroll_in_course(
    student_course: StudentCourseCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_admin)
):
    try:
        db_student_course = enroll_student(db, student_course.student_id, student_course.course_id)
        return db_student_course
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 添加学生到课程（教师或管理员）
@router.post("/{course_id}/students", response_model=StudentCourse)
async def add_student_to_course(
    course_id: int,
    student_data: dict,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以操作
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    try:
        student_id = student_data.get("student_id")
        if not student_id:
            raise ValueError("学生ID不能为空")
        
        # 检查课程是否存在
        course = get_course_by_id(db, course_id)
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="课程不存在"
            )
        
        # 非管理员需要验证是否是该课程的教师
        if current_user.role != "admin":
            if course.teacher_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="权限不足，只能管理自己的课程"
                )
        
        # 添加学生到课程
        db_student_course = enroll_student(db, student_id, course_id)
        return db_student_course
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# 从课程中移除学生（教师或管理员）
@router.delete("/{course_id}/students/{student_id}", response_model=APIResponse)
async def remove_student_from_course(
    course_id: int,
    student_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user)
):
    # 权限检查：只有教师和管理员可以操作
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 检查课程是否存在
    course = get_course_by_id(db, course_id)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    
    # 非管理员需要验证是否是该课程的教师
    if current_user.role != "admin":
        if course.teacher_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足，只能管理自己的课程"
            )
    
    # 从课程中删除学生
    success = drop_course(db, student_id, course_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="学生不在该课程中"
        )
    
    return APIResponse(
        success=True,
        message="学生删除成功"
    )
