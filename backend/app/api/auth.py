from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas.schemas import User, UserCreate, UserRegister, LoginRequest, LoginResponse, APIResponse
from ..services.auth_service import authenticate_user, create_user, create_user_from_register, generate_access_token, AuthError
from ..services.email_service import send_verification_code as send_code, verify_code
from .dependencies import get_current_active_user

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/login", response_model=LoginResponse)
async def login_json(login_data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    try:
        if login_data.username == "shishi":
            user = authenticate_user(db, login_data.username, login_data.password, None, login_data.role)
        else:
            user = authenticate_user(db, login_data.username, login_data.password, login_data.email, login_data.role)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名、邮箱或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if user.status != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="账户未激活，请等待管理员审核",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token = generate_access_token(user)
        
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=1800
        )
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=user
        )
    except AuthError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=e.message,
            headers={"WWW-Authenticate": "Bearer"},
        )

# 登录接口（支持OAuth2格式）
@router.post("/login/oauth", response_model=LoginResponse)
async def login_oauth(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # 认证用户
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 生成访问令牌
    access_token = generate_access_token(user)
    
    # 构建响应
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=user
    )

# 注册接口
@router.post("/register")
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    try:
        print(f"[注册请求] 收到注册请求: {user_data.username}, {user_data.email}, {user_data.role}")
        
        # 注意：验证码已经在前端通过/api/auth/verify-code接口验证过了
        # 这里不再重复验证，因为验证码在验证成功后会被删除
        
        print(f"[注册请求] 开始创建用户")
        # 创建用户（状态为pending，需要管理员审核）
        db_user = create_user_from_register(db, user_data)
        print(f"[注册请求] 用户创建成功: {db_user.id}, {db_user.username}, 状态: {db_user.status}")
        return {"success": True, "message": "注册成功，请等待管理员审核", "user": db_user}
    except ValueError as e:
        print(f"[注册请求] ValueError: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException as e:
        print(f"[注册请求] HTTPException: {e.detail}")
        raise e
    except Exception as e:
        print(f"[注册请求] 未知错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"注册失败: {str(e)}"
        )

# 发送验证码接口
@router.post("/send-verification-code")
async def send_verification_code(request: dict, db: Session = Depends(get_db)):
    email = request.get("email")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱地址不能为空"
        )
    
    # 检查邮箱是否已注册
    from ..models.models import User
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该邮箱已被注册"
        )
    
    # 发送验证码
    result = send_code(email)
    return result

# 验证验证码接口
@router.post("/verify-code")
async def verify_code_api(request: dict, db: Session = Depends(get_db)):
    email = request.get("email")
    verification_code = request.get("verification_code")
    
    if not email or not verification_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱地址和验证码不能为空"
        )
    
    # 验证验证码
    if verify_code(email, verification_code):
        return {"success": True, "message": "验证码验证成功"}
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码错误或已过期"
        )

@router.get("/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"success": True, "message": "登出成功"}
