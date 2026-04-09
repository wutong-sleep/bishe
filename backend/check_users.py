import Exception
import print
import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='root',
        port=3306,
        database='attendance_system'
    )
    
    cursor = connection.cursor()
    cursor.execute("SELECT id, username, email, role, status FROM users")
    users = cursor.fetchall()
    
    print("现有用户信息：")
    print("ID | 用户名 | 邮箱 | 角色 | 状态")
    print("-" * 50)
    
    for user in users:
        print(f"{user[0]} | {user[1]} | {user[2]} | {user[3]} | {user[4]}")
    
    if not users:
        print("数据库中暂无用户，请先注册。")
    
    cursor.close()
    connection.close()
except Exception as e:
    print(f"查询用户失败: {e}")