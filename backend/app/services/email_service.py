import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
import random
import os
from datetime import datetime, timedelta
from typing import Dict

# 验证码存储（实际项目中应该使用Redis等缓存）
verification_codes: Dict[str, Dict] = {}

def generate_verification_code(length: int = 6) -> str:
    """生成验证码"""
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])

def send_email_notification(recipient_email: str, code: str) -> bool:
    """
    发送邮箱验证码
    :param recipient_email: 收件人邮箱
    :param code: 验证码
    :return: 是否发送成功
    """
    try:
        # 邮件配置
        sender_email = os.getenv("SMTP_EMAIL", "2181644171@qq.com")
        password = os.getenv("SMTP_PASSWORD", "jeqsumjvpkzrebbh")  # 授权码
        smtp_server = os.getenv("SMTP_SERVER", "smtp.qq.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        
        # 创建邮件
        message = MIMEMultipart()
        message["From"] = formataddr(["高校课堂考勤系统", sender_email])
        message["To"] = formataddr(["用户", recipient_email])
        message["Subject"] = "高校课堂考勤系统 - 验证码"
        
        body = f"""
        尊敬的用户：
        
        您好！您正在注册高校课堂考勤系统，您的验证码是：
        
        【{code}】
        
        验证码有效期为10分钟，请尽快完成注册。
        
        如果这不是您本人的操作，请忽略此邮件。
        
        高校课堂考勤系统
        {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        message.attach(MIMEText(body, "plain", "utf-8"))
        
        # 发送邮件
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, password)
            server.sendmail(sender_email, recipient_email, message.as_string())
        
        return True
    except Exception as e:
        print(f"发送邮件失败: {e}")
        return False

def save_verification_code(email: str, code: str) -> None:
    """保存验证码"""
    verification_codes[email] = {
        "code": code,
        "expire_time": datetime.now() + timedelta(minutes=10)
    }

def verify_code(email: str, code: str) -> bool:
    """验证验证码"""
    if email not in verification_codes:
        return False
    
    stored_code = verification_codes[email]
    
    # 检查验证码是否过期
    if datetime.now() > stored_code["expire_time"]:
        del verification_codes[email]
        return False
    
    # 检查验证码是否正确
    if stored_code["code"] != code:
        return False
    
    # 验证成功，删除验证码
    del verification_codes[email]
    return True

def send_verification_code(email: str) -> Dict[str, any]:
    """
    发送验证码
    :param email: 邮箱地址
    :return: 结果字典
    """
    # 检查邮箱格式
    import re
    email_pattern = r"^[1-9]\d{4,}@qq\.com$"
    if not re.match(email_pattern, email):
        return {"success": False, "message": "请输入有效的QQ邮箱"}
    
    # 生成验证码
    code = generate_verification_code()
    
    # 保存验证码
    save_verification_code(email, code)
    
    # 发送邮件
    if send_email_notification(email, code):
        return {"success": True, "message": "验证码已发送"}
    else:
        return {"success": False, "message": "发送验证码失败，请稍后重试"}