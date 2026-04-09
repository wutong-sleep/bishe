<template>
  <div class="register-page">
    <div class="login-container">
      <div class="login-card">
        <h1>🎓 高校课堂考勤系统</h1>
        <form @submit.prevent="handleRegister">
          <h2>📝 用户注册</h2>
          <div class="form-group">
            <label>角色</label>
            <select v-model="registerForm.role" required>
              <option value="">请选择角色</option>
              <option value="teacher">教师</option>
              <option value="student">学生</option>
            </select>
          </div>
          <div class="form-group">
            <label>姓名</label>
            <input type="text" v-model="registerForm.name" required />
          </div>
          <div class="form-group">
            <label>联系电话</label>
            <input type="tel" v-model="registerForm.phone" required pattern="^1[3-9]\d{9}$" />
          </div>
          <div class="form-group">
            <label>QQ邮箱</label>
            <input type="email" v-model="registerForm.email" required pattern="^[1-9]\d{4,}@qq\.com$" />
          </div>
          <div class="form-group">
            <label>账号</label>
            <input type="text" v-model="registerForm.username" required minlength="3" maxlength="50" />
          </div>
          <div class="form-group">
            <label>密码</label>
            <input type="password" v-model="registerForm.password" required minlength="8" />
          </div>
          <div class="form-group">
            <label>确认密码</label>
            <input type="password" v-model="registerForm.confirmPassword" required />
          </div>
          <div class="form-group">
            <label>验证码</label>
            <div class="code-input">
              <input type="text" v-model="registerForm.verificationCode" required maxlength="6" placeholder="请输入6位验证码" />
              <button type="button" class="btn btn-send" @click="sendCode" :disabled="countdown > 0">
                {{ countdown > 0 ? `${countdown}秒后重发` : '发送验证码' }}
              </button>
            </div>
          </div>
          <div class="error-message" v-if="errorMessage">{{ errorMessage }}</div>
          <div class="success-message" v-if="successMessage">{{ successMessage }}</div>
          <button type="submit" class="btn btn-register">注册</button>
        </form>
        <div class="login-link">
          <p>已有账号？<router-link to="/login">立即登录</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '@/api'
import { validateEmail, validatePhone } from '@/utils'

const router = useRouter()

const registerForm = ref({
  role: '',
  name: '',
  phone: '',
  email: '',
  username: '',
  password: '',
  confirmPassword: '',
  verificationCode: ''
})

const errorMessage = ref('')
const successMessage = ref('')
const countdown = ref(0)
let countdownTimer = null

const sendCode = async () => {
  errorMessage.value = ''
  successMessage.value = ''

  if (!validateEmail(registerForm.value.email)) {
    errorMessage.value = '请输入有效的QQ邮箱'
    return
  }

  try {
    await authApi.sendVerificationCode(registerForm.value.email)
    successMessage.value = '验证码已发送，请查收邮件'
    countdown.value = 60
    countdownTimer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) {
        clearInterval(countdownTimer)
      }
    }, 1000)
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '发送验证码失败，请稍后重试'
  }
}

const handleRegister = async () => {
  errorMessage.value = ''
  successMessage.value = ''

  if (!registerForm.value.role) {
    errorMessage.value = '请选择角色'
    return
  }

  if (registerForm.value.password !== registerForm.value.confirmPassword) {
    errorMessage.value = '两次输入的密码不一致'
    return
  }

  if (registerForm.value.password.length < 8) {
    errorMessage.value = '密码长度至少8位'
    return
  }

  if (!validatePhone(registerForm.value.phone)) {
    errorMessage.value = '请输入有效的手机号码'
    return
  }

  if (!validateEmail(registerForm.value.email)) {
    errorMessage.value = '请输入有效的QQ邮箱'
    return
  }

  if (registerForm.value.verificationCode.length !== 6) {
    errorMessage.value = '请输入6位验证码'
    return
  }

  try {
    await authApi.register(registerForm.value)
    successMessage.value = '注册成功！请等待管理员审核。'
    setTimeout(() => {
      router.push('/login')
    }, 3000)
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '注册失败'
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-container {
  width: 100%;
  max-width: 450px;
  padding: 20px;
}

.login-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.login-card h1 {
  text-align: center;
  font-size: 24px;
  margin-bottom: 30px;
  color: #333;
}

.login-card h2 {
  text-align: center;
  font-size: 18px;
  margin-bottom: 25px;
  color: #666;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 12px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #667eea;
}

.code-input {
  display: flex;
  gap: 10px;
}

.code-input input {
  flex: 1;
}

.btn-send {
  padding: 12px 15px;
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  white-space: nowrap;
}

.btn-send:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.error-message {
  color: #dc3545;
  text-align: center;
  margin-bottom: 15px;
  padding: 10px;
  background: #ffebee;
  border-radius: 4px;
}

.success-message {
  color: #28a745;
  text-align: center;
  margin-bottom: 15px;
  padding: 10px;
  background: #d4edda;
  border-radius: 4px;
}

.btn-register {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  margin-top: 10px;
}

.btn-register:hover {
  opacity: 0.9;
}

.login-link {
  text-align: center;
  margin-top: 20px;
  color: #666;
}

.login-link a {
  color: #667eea;
  text-decoration: none;
}
</style>
