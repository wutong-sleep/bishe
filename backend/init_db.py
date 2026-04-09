from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.models import User, RoleEnum
from app.security.security import get_password_hash

def init_db():
    db = SessionLocal()
    try:
        # 先删除所有表（开发环境）
        Base.metadata.drop_all(bind=engine)
        print("数据库表删除成功")
        
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        print("数据库表创建成功")
        
        # 检查是否已存在管理员账户
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            # 创建默认管理员账户
            hashed_password = get_password_hash("admin123")
            admin_user = User(
                username="admin",
                email="123456@qq.com",
                password_hash=hashed_password,
                role=RoleEnum.admin,
                name="管理员",
                status="active"
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            print("默认管理员账户创建成功")
            print("用户名: admin")
            print("密码: admin123")
            print("邮箱: 123456@qq.com")
        else:
            print("管理员账户已存在")
            print("用户名: admin")
            print("密码: admin123")
            print("邮箱: 123456@qq.com")
        
        # 创建特殊测试管理员账户（无需邮箱验证）
        test_admin = db.query(User).filter(User.username == "shishi").first()
        if not test_admin:
            # 创建测试管理员账户
            hashed_password = get_password_hash("123456")
            test_admin_user = User(
                username="shishi",
                email="666666@qq.com",
                password_hash=hashed_password,
                role=RoleEnum.admin,
                name="测试管理员",
                status="active"
            )
            db.add(test_admin_user)
            db.commit()
            db.refresh(test_admin_user)
            print("测试管理员账户创建成功")
            print("用户名: shishi")
            print("密码: 123456")
            print("注: 此账户登录时无需邮箱验证")
        else:
            print("测试管理员账户已存在")
            print("用户名: shishi")
            print("密码: 123456")
            print("注: 此账户登录时无需邮箱验证")
        
    except Exception as e:
        print(f"初始化数据库失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()