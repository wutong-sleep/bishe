from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import time
import os

from app.api import auth, courses, attendances, leave_applications, stats, system, classes
from app.database import engine, Base
from app.models import models  # 确保所有模型被导入

# 创建数据库表
try:
    Base.metadata.create_all(bind=engine)
    print("数据库表创建成功")
except Exception as e:
    print(f"数据库表创建失败: {e}")
    print("服务器将继续运行，但某些功能可能无法使用")

# 创建FastAPI应用
app = FastAPI(
    title="高校课堂考勤系统",
    description="基于FastAPI的高校课堂考勤系统API",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 中间件：请求日志
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # 处理请求
    response = await call_next(request)
    
    # 添加安全头
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' http://localhost:8002;"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    # 计算处理时间
    process_time = time.time() - start_time
    
    # 记录请求信息
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s")
    
    return response

# 中间件：错误处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": "服务器内部错误", "error": str(exc)}
    )

# 注册路由（必须在静态文件服务之前）
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(attendances.router)
app.include_router(leave_applications.router)
app.include_router(stats.router)
app.include_router(system.router)
app.include_router(classes.router)

# 挂载静态文件服务（挂载到/static路径）
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir, html=True), name="frontend")
    print(f"静态文件服务已挂载，目录: {frontend_dir}")
else:
    print(f"前端目录不存在: {frontend_dir}")

# 根路径
@app.get("/")
async def root():
    from fastapi.responses import FileResponse
    frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
    login_html_path = os.path.join(frontend_dir, "login.html")
    return FileResponse(login_html_path)

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)
