from datetime import datetime, timedelta
from typing import Optional
import os
import hashlib
from jose import JWTError, jwt
from passlib.context import CryptContext
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取环境变量
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

# 密码上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 验证密码
def verify_password(plain_password: str, hashed_password: str) -> bool:
    # 首先尝试使用bcrypt验证
    if hashed_password.startswith("$2b$"):
        return pwd_context.verify(plain_password, hashed_password)
    # 否则使用MD5验证（兼容旧密码）
    return get_md5_hash(plain_password) == hashed_password

# 获取密码哈希
def get_password_hash(password: str) -> str:
    # 使用MD5生成密码哈希
    return get_md5_hash(password)

# 获取MD5哈希（用于兼容旧密码）
def get_md5_hash(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()

# JWT创建访问令牌
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# 解码访问令牌
def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

# 验证密码复杂度
def validate_password_strength(password: str) -> bool:
    # 密码长度至少8位
    if len(password) < 8:
        return False
    # 包含至少一个大写字母
    if not any(c.isupper() for c in password):
        return False
    # 包含至少一个小写字母
    if not any(c.islower() for c in password):
        return False
    # 包含至少一个数字
    if not any(c.isdigit() for c in password):
        return False
    # 包含至少一个特殊字符
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if not any(c in special_chars for c in password):
        return False
    return True
