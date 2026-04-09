from sqlalchemy.orm import Session
from typing import Optional, Tuple
from datetime import datetime, timedelta
from ..models.models import User
from ..schemas.schemas import UserCreate, UserRegister
from ..security.security import verify_password, get_password_hash, create_access_token, validate_password_strength
import os
from dotenv import load_dotenv

load_dotenv()

MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "2"))
LOCKOUT_DURATION = int(os.getenv("LOCKOUT_DURATION", "30"))
print(f"[安全配置] MAX_LOGIN_ATTEMPTS={MAX_LOGIN_ATTEMPTS}, LOCKOUT_DURATION={LOCKOUT_DURATION}")

class AuthError(Exception):
    def __init__(self, message: str, error_type: str = "auth_failed"):
        self.message = message
        self.error_type = error_type
        super().__init__(self.message)

def authenticate_user(db: Session, username: str, password: str, email: str = None, role: str = None) -> Optional[User]:
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    
    if role and user.role != role:
        return None
    
    if email and user.email != email:
        return None
    
    if user.locked_until and user.locked_until > datetime.utcnow():
        remaining = int((user.locked_until - datetime.utcnow()).total_seconds())
        raise AuthError(f"账户已锁定，请{remaining}秒后再试", "account_locked")
    
    if not verify_password(password, user.password_hash):
        user.login_attempts = (user.login_attempts or 0) + 1
        print(f"[登录失败] 用户 {username} 尝试次数: {user.login_attempts}/{MAX_LOGIN_ATTEMPTS}")
        if user.login_attempts >= MAX_LOGIN_ATTEMPTS:
            user.locked_until = datetime.utcnow() + timedelta(seconds=LOCKOUT_DURATION)
            db.commit()
            print(f"[账户锁定] 用户 {username} 已锁定 {LOCKOUT_DURATION} 秒")
            raise AuthError(f"登录失败次数过多，账户已锁定{LOCKOUT_DURATION}秒", "account_locked")
        db.commit()
        return None
    
    user.login_attempts = 0
    user.locked_until = None
    db.commit()
    
    return user

def create_user(db: Session, user: UserCreate, status: str = "active") -> User:
    if not validate_password_strength(user.password):
        raise ValueError("密码强度不足，需要包含大小写字母、数字和特殊字符，长度至少8位")
    
    if db.query(User).filter(User.username == user.username).first():
        raise ValueError("用户名已存在")
    
    if db.query(User).filter(User.email == user.email).first():
        raise ValueError("邮箱已存在")
    
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        role=user.role,
        name=user.name,
        phone=getattr(user, 'phone', None),
        status=status,
        login_attempts=0
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_user_from_register(db: Session, user_data: UserRegister) -> User:
    if not validate_password_strength(user_data.password):
        raise ValueError("密码强度不足，需要包含大小写字母、数字和特殊字符，长度至少8位")
    
    if db.query(User).filter(User.username == user_data.username).first():
        raise ValueError("用户名已存在")
    
    if db.query(User).filter(User.email == user_data.email).first():
        raise ValueError("邮箱已存在")
    
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        role=user_data.role,
        name=user_data.name,
        phone=user_data.phone,
        status="pending",
        login_attempts=0
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()

def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()

def generate_access_token(user: User) -> str:
    from datetime import timedelta
    access_token_expires = timedelta(minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")))
    access_token = create_access_token(
        data={"sub": user.username, "id": user.id, "role": user.role},
        expires_delta=access_token_expires
    )
    return access_token

def change_password(db: Session, user_id: int, new_password: str) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError("用户不存在")
    
    if not validate_password_strength(new_password):
        raise ValueError("密码强度不足，需要包含大小写字母、数字和特殊字符，长度至少8位")
    
    if verify_password(new_password, user.password_hash):
        raise ValueError("新密码不能与当前密码相同")
    
    if user.previous_password_hash and verify_password(new_password, user.previous_password_hash):
        raise ValueError("新密码不能与上一次密码相同")
    
    user.previous_password_hash = user.password_hash
    user.password_hash = get_password_hash(new_password)
    db.commit()
    db.refresh(user)
    return user
