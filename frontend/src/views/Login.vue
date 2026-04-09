<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-card">
        <h1>🎓 高校课堂考勤系统</h1>
        <form @submit.prevent="handleLogin">
          <h2>👋 用户登录</h2>
          <div class="form-group">
            <label>角色</label>
            <select v-model="loginForm.role" required>
              <option value="">请选择角色</option>
              <option value="admin">管理员</option>
              <option value="teacher">教师</option>
              <option value="student">学生</option>
            </select>
          </div>
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="loginForm.username" required />
          </div>
          <div class="form-group">
            <label>QQ邮箱</label>
            <input type="email" v-model="loginForm.email" required pattern="^[1-9]\d{4,}@qq\.com$" />
          </div>
          <div class="form-group">
            <label>密码</label>
            <input type="password" v-model="loginForm.password" required />
          </div>
          <div class="error-message" v-if="errorMessage">{{ errorMessage }}</div>
          <button type="submit" class="btn btn-login">登录</button>
        </form>
        <div class="login-link">
          <p>还没有账号？<router-link to="/register">立即注册</router-link></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/api'
import { validateEmail } from '@/utils'

const router = useRouter()
const authStore = useAuthStore()

const loginForm = ref({
  role: '',
  username: '',
  email: '',
  password: ''
})

const errorMessage = ref('')

const handleLogin = async () => {
  errorMessage.value = ''

  if (!loginForm.value.role) {
    errorMessage.value = '请选择角色'
    return
  }

  if (!validateEmail(loginForm.value.email)) {
    errorMessage.value = '请输入有效的QQ邮箱'
    return
  }

  try {
    await authStore.login(loginForm.value)
    router.push('/index')
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '用户名、邮箱或密码错误'
  }
}
</script>

<style scoped>
.login-page {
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
  margin-bottom: 20px;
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

.error-message {
  color: #dc3545;
  text-align: center;
  margin-bottom: 15px;
  padding: 10px;
  background: #ffebee;
  border-radius: 4px;
}

.btn-login {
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

.btn-login:hover {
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
