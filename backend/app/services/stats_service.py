from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List, Optional
from datetime import date, datetime, timedelta
from ..models.models import Attendance, Course, StudentCourse, User

# 获取学生的考勤统计
def get_student_attendance_stats(db: Session, student_id: int, course_id: Optional[int] = None) -> Dict:
    # 构建查询
    query = db.query(
        Attendance.status,
        func.count(Attendance.id).label('count')
    ).filter(
        Attendance.student_id == student_id
    )
    
    # 如果指定了课程，添加课程过滤
    if course_id:
        query = query.filter(Attendance.course_id == course_id)
    
    # 执行查询
    results = query.group_by(Attendance.status).all()
    
    # 计算统计数据
    stats = {
        'total_classes': 0,
        'present_count': 0,
        'absent_count': 0,
        'late_count': 0,
        'excused_count': 0,
        'attendance_rate': 0.0
    }
    
    for status, count in results:
        stats['total_classes'] += count
        if status == 'present':
            stats['present_count'] = count
        elif status == 'absent':
            stats['absent_count'] = count
        elif status == 'late':
            stats['late_count'] = count
        elif status == 'excused':
            stats['excused_count'] = count
    
    # 计算出勤率
    if stats['total_classes'] > 0:
        stats['attendance_rate'] = (stats['present_count'] + stats['excused_count']) / stats['total_classes'] * 100
    
    return stats

# 获取课程的考勤统计
def get_course_attendance_stats(db: Session, course_id: int) -> Dict:
    # 构建查询
    results = db.query(
        Attendance.status,
        func.count(Attendance.id).label('count')
    ).filter(
        Attendance.course_id == course_id
    ).group_by(Attendance.status).all()
    
    # 计算统计数据
    stats = {
        'total_records': 0,
        'present_count': 0,
        'absent_count': 0,
        'late_count': 0,
        'excused_count': 0,
        'average_attendance_rate': 0.0
    }
    
    for status, count in results:
        stats['total_records'] += count
        if status == 'present':
            stats['present_count'] = count
        elif status == 'absent':
            stats['absent_count'] = count
        elif status == 'late':
            stats['late_count'] = count
        elif status == 'excused':
            stats['excused_count'] = count
    
    # 计算平均出勤率
    if stats['total_records'] > 0:
        stats['average_attendance_rate'] = (stats['present_count'] + stats['excused_count']) / stats['total_records'] * 100
    
    return stats

# 获取课程的学生考勤统计列表
def get_course_student_stats(db: Session, course_id: int) -> List[Dict]:
    # 获取课程的所有学生
    students = db.query(User).join(
        StudentCourse, StudentCourse.student_id == User.id
    ).filter(
        StudentCourse.course_id == course_id,
        User.role == 'student'
    ).all()
    
    # 计算每个学生的考勤统计
    stats_list = []
    for student in students:
        student_stats = get_student_attendance_stats(db, student.id, course_id)
        stats_list.append({
            'student_id': student.id,
            'student_name': student.name,
            'student_username': student.username,
            'stats': student_stats
        })
    
    # 按出勤率排序
    stats_list.sort(key=lambda x: x['stats']['attendance_rate'], reverse=True)
    
    return stats_list

# 获取时间段内的考勤统计
def get_attendance_stats_by_period(db: Session, start_date: date, end_date: date, course_id: Optional[int] = None) -> Dict:
    # 构建查询
    query = db.query(
        Attendance.status,
        func.count(Attendance.id).label('count')
    ).filter(
        Attendance.attendance_date >= start_date,
        Attendance.attendance_date <= end_date
    )
    
    # 如果指定了课程，添加课程过滤
    if course_id:
        query = query.filter(Attendance.course_id == course_id)
    
    # 执行查询
    results = query.group_by(Attendance.status).all()
    
    # 计算统计数据
    stats = {
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_records': 0,
        'present_count': 0,
        'absent_count': 0,
        'late_count': 0,
        'excused_count': 0,
        'attendance_rate': 0.0
    }
    
    for status, count in results:
        stats['total_records'] += count
        if status == 'present':
            stats['present_count'] = count
        elif status == 'absent':
            stats['absent_count'] = count
        elif status == 'late':
            stats['late_count'] = count
        elif status == 'excused':
            stats['excused_count'] = count
    
    # 计算出勤率
    if stats['total_records'] > 0:
        stats['attendance_rate'] = (stats['present_count'] + stats['excused_count']) / stats['total_records'] * 100
    
    return stats

# 获取最近N天的考勤趋势
def get_attendance_trend(db: Session, days: int = 30, course_id: Optional[int] = None) -> List[Dict]:
    # 计算开始日期
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    # 生成日期列表
    date_list = []
    current_date = start_date
    while current_date <= end_date:
        date_list.append(current_date)
        current_date += timedelta(days=1)
    
    # 获取每天的考勤统计
    trend = []
    for current_date in date_list:
        day_stats = get_attendance_stats_by_period(db, current_date, current_date, course_id)
        trend.append({
            'date': current_date.isoformat(),
            'attendance_rate': day_stats['attendance_rate'],
            'present_count': day_stats['present_count'],
            'absent_count': day_stats['absent_count'],
            'late_count': day_stats['late_count'],
            'excused_count': day_stats['excused_count']
        })
    
    return trend
