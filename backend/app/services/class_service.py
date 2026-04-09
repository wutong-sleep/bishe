from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.models import Class
from ..schemas.schemas import SystemNoticeCreate

def create_class(db: Session, class_data) -> Class:
    db_class = Class(
        class_code=class_data.class_code,
        class_name=class_data.class_name,
        image_url=class_data.image_url,
        department=class_data.department,
        major=class_data.major,
        head_teacher=class_data.head_teacher,
        student_count=class_data.student_count or 0,
        renshu=str(class_data.student_count) if class_data.student_count else '0',
        banzhuren=class_data.head_teacher or '',
        lianxidianhua='',
        banjiweizhi=''
    )
    db.add(db_class)
    db.commit()
    db.refresh(db_class)
    return db_class

def get_classes(db: Session, skip: int = 0, limit: int = 100) -> List[Class]:
    return db.query(Class).offset(skip).limit(limit).all()

def get_class_by_id(db: Session, class_id: int) -> Optional[Class]:
    return db.query(Class).filter(Class.id == class_id).first()

def update_class(db: Session, class_id: int, class_data: dict) -> Optional[Class]:
    db_class = db.query(Class).filter(Class.id == class_id).first()
    if not db_class:
        return None

    for key, value in class_data.items():
        if key == 'student_count':
            setattr(db_class, 'student_count', value)
            setattr(db_class, 'renshu', str(value) if value else '0')
        elif key == 'head_teacher':
            setattr(db_class, 'head_teacher', value)
            setattr(db_class, 'banzhuren', value or '')
        elif hasattr(db_class, key):
            setattr(db_class, key, value)

    db.commit()
    db.refresh(db_class)
    return db_class

def delete_class(db: Session, class_id: int) -> bool:
    db_class = db.query(Class).filter(Class.id == class_id).first()
    if not db_class:
        return False

    db.delete(db_class)
    db.commit()
    return True