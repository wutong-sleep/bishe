import hashlib

# 要加密的字符串
password = "YZG@.com"

# 生成MD5哈希
md5_hash = hashlib.md5(password.encode()).hexdigest()

print(f"字符串: {password}")
print(f"MD5加密结果: {md5_hash}")