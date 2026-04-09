<template>
  <div class="profile-page">
    <div class="card">
      <div class="card-header">
        <h2>👤 个人中心</h2>
      </div>
      <div class="card-body">
        <div class="profile-section">
          <div class="avatar-section">
            <div class="avatar" :style="{ backgroundImage: `url(${authStore.user?.photo || defaultAvatar})` }">
              <span v-if="!authStore.user?.photo">{{ authStore.user?.name?.charAt(0) }}</span>
            </div>
            <input type="file" ref="photoInput" @change="handlePhotoUpload" accept="image/*" style="display: none;" />
            <button @click="$refs.photoInput.click()" class="btn btn-secondary btn-sm">更换头像</button>
          </div>

          <form @submit.prevent="updateProfile" class="profile-form">
            <div class="form-row">
              <div class="form-group">
                <label>用户名</label>
                <input type="text" v-model="profileForm.username" disabled />
              </div>
              <div class="form-group">
                <label>姓名</label>
                <input type="text" v-model="profileForm.name" required />
              </div>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label>邮箱</label>
                <input type="email" v-model="profileForm.email" required />
              </div>
              <div class="form-group">
                <label>手机号</label>
                <input type="tel" v-model="profileForm.phone" />
              </div>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label>性别</label>
                <select v-model="profileForm.gender">
                  <option value="">请选择</option>
                  <option value="男">男</option>
                  <option value="女">女</option>
                </select>
              </div>
              <div class="form-group" v-if="authStore.isStudent">
                <label>学号</label>
                <input type="text" v-model="profileForm.student_id" :disabled="!!authStore.user?.student_id" />
              </div>
              <div class="form-group" v-if="authStore.isTeacher">
                <label>教师工号</label>
                <input type="text" v-model="profileForm.teacher_id" :disabled="!!authStore.user?.teacher_id" />
              </div>
            </div>

            <template v-if="authStore.isStudent">
              <div class="form-row">
                <div class="form-group">
                  <label>年级</label>
                  <input type="text" v-model="profileForm.grade" placeholder="如：2024级" />
                </div>
                <div class="form-group">
                  <label>专业</label>
                  <input type="text" v-model="profileForm.major" list="majorList" placeholder="输入专业名称" />
                  <datalist id="majorList">
                    <option value="计算机科学与技术"></option>
                    <option value="软件工程"></option>
                    <option value="人工智能"></option>
                    <option value="数据科学"></option>
                    <option value="网络工程"></option>
                    <option value="信息安全"></option>
                    <option value="电子信息工程"></option>
                    <option value="通信工程"></option>
                  </datalist>
                </div>
              </div>
              <div class="form-row">
                <div class="form-group">
                  <label>班级</label>
                  <input type="text" v-model="profileForm.class_name" placeholder="如：计算机2401班" />
                </div>
              </div>
            </template>

            <template v-if="authStore.isTeacher">
              <div class="form-row">
                <div class="form-group">
                  <label>职称</label>
                  <select v-model="profileForm.title">
                    <option value="">请选择</option>
                    <option value="教授">教授</option>
                    <option value="副教授">副教授</option>
                    <option value="讲师">讲师</option>
                    <option value="助教">助教</option>
                  </select>
                </div>
              </div>
            </template>

            <div class="error-message" v-if="errorMessage">{{ errorMessage }}</div>
            <button type="submit" class="btn btn-primary">保存个人信息</button>
          </form>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>🔒 修改密码</h2>
      </div>
      <div class="card-body">
        <form @submit.prevent="changePassword" class="password-form">
          <div class="form-group">
            <label>当前密码</label>
            <input type="password" v-model="passwordForm.currentPassword" required />
          </div>
          <div class="form-group">
            <label>新密码</label>
            <input type="password" v-model="passwordForm.newPassword" required minlength="6" />
          </div>
          <div class="form-group">
            <label>确认新密码</label>
            <input type="password" v-model="passwordForm.confirmPassword" required minlength="6" />
          </div>
          <div class="error-message" v-if="passwordError">{{ passwordError }}</div>
          <button type="submit" class="btn btn-primary">修改密码</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { authApi, systemApi } from '@/api'

const authStore = useAuthStore()
const defaultAvatar = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSI1MCIgY3k9IjUwIiByPSI1MCIgZmlsbD0iIzY2N2VlYSIvPjxjaXJjbGUgY3g9IjUwIiBjeT0iNDAiIHI9IjE4IiBmaWxsPSJ3aGl0ZSIvPjxlbGxpcHNlIGN4PSI1MCIgY3k9Ijg1IiByeD0iMjUiIHJ5PSIxMiIgZmlsbD0id2hpdGUiLz48L3N2Zz4='

const photoInput = ref(null)
const errorMessage = ref('')
const passwordError = ref('')

const profileForm = ref({
  username: '',
  name: '',
  email: '',
  phone: '',
  gender: '',
  student_id: '',
  teacher_id: '',
  grade: '',
  major: '',
  class_name: '',
  title: ''
})

const passwordForm = ref({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const loadProfile = () => {
  const user = authStore.user
  if (user) {
    profileForm.value = {
      username: user.username,
      name: user.name,
      email: user.email,
      phone: user.phone || '',
      gender: user.gender || '',
      student_id: user.student_id || '',
      teacher_id: user.teacher_id || '',
      grade: user.grade || '',
      major: user.major || '',
      class_name: user.class_name || '',
      title: user.title || ''
    }
  }
}

const updateProfile = async () => {
  errorMessage.value = ''
  try {
    await systemApi.updateUser(authStore.user.id, profileForm.value)
    await authStore.fetchUser()
    alert('个人信息更新成功')
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '更新失败'
  }
}

const handlePhotoUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  const formData = new FormData()
  formData.append('file', file)

  try {
    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    })
    const data = await response.json()

    await systemApi.updateUser(authStore.user.id, { photo: data.url })
    await authStore.fetchUser()
    loadProfile()
    alert('头像上传成功')
  } catch (error) {
    console.error('上传失败:', error)
    alert('头像上传失败')
  }
}

const changePassword = async () => {
  passwordError.value = ''

  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
    passwordError.value = '两次输入的密码不一致'
    return
  }

  if (passwordForm.value.newPassword.length < 6) {
    passwordError.value = '新密码长度不能少于6位'
    return
  }

  try {
    await authApi.changePassword({
      current_password: passwordForm.value.currentPassword,
      new_password: passwordForm.value.newPassword
    })
    passwordForm.value = {
      currentPassword: '',
      newPassword: '',
      confirmPassword: ''
    }
    alert('密码修改成功')
  } catch (error) {
    passwordError.value = error.response?.data?.detail || '密码修改失败'
  }
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.profile-page {
  max-width: 900px;
}

.card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.card-header {
  padding: 20px;
  border-bottom: 1px solid #e9ecef;
}

.card-header h2 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.card-body {
  padding: 30px;
}

.profile-section {
  display: flex;
  gap: 40px;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.avatar {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background-size: cover;
  background-position: center;
  background-color: #667eea;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 48px;
  font-weight: bold;
  border: 4px solid #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.profile-form {
  flex: 1;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.form-group {
  margin-bottom: 0;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
  font-size: 14px;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #667eea;
}

.form-group input:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
}

.password-form {
  max-width: 500px;
}

.password-form .form-group {
  margin-bottom: 20px;
}

.btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-sm {
  padding: 6px 16px;
  font-size: 13px;
}

.error-message {
  color: #dc3545;
  padding: 10px 15px;
  background: #ffebee;
  border-radius: 6px;
  margin-bottom: 15px;
  font-size: 14px;
}
</style>
