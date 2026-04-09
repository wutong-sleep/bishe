<template>
  <div class="users-page">
    <div class="card">
      <div class="card-header">
        <h2>用户管理</h2>
        <button @click="showAddModal = true" class="btn btn-primary">添加用户</button>
      </div>
      <div class="card-body">
        <div class="tabs">
          <button v-for="tab in tabs" :key="tab.key" :class="['tab-btn', { active: currentTab === tab.key }]" @click="switchTab(tab.key)">
            {{ tab.label }}
          </button>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>姓名</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>创建时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(user, index) in filteredUsers" :key="user.id">
              <td>{{ index }}</td>
              <td>{{ user.username }}</td>
              <td>{{ user.name }}</td>
              <td>{{ user.email }}</td>
              <td>{{ getRoleText(user.role) }}</td>
              <td>{{ getStatusText(user.status) }}</td>
              <td>{{ formatDate(user.created_at) }}</td>
              <td>
                <template v-if="user.status === 'pending'">
                  <button @click="approveUser(user.id)" class="btn btn-sm btn-success">审核通过</button>
                  <button @click="rejectUser(user.id)" class="btn btn-sm btn-danger">拒绝</button>
                </template>
                <template v-else>
                  <button @click="openEditModal(user)" class="btn btn-sm btn-warning">编辑</button>
                  <button @click="deleteUser(user.id)" class="btn btn-sm btn-danger">删除</button>
                </template>
              </td>
            </tr>
            <tr v-if="filteredUsers.length === 0">
              <td colspan="8" class="empty-cell">暂无用户</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="modal" v-if="showAddModal">
      <div class="modal-content">
        <h3>添加用户</h3>
        <form @submit.prevent="addUser">
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="userForm.username" required />
          </div>
          <div class="form-group">
            <label>姓名</label>
            <input type="text" v-model="userForm.name" required />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input type="email" v-model="userForm.email" required />
          </div>
          <div class="form-group">
            <label>电话</label>
            <input type="tel" v-model="userForm.phone" required />
          </div>
          <div class="form-group">
            <label>密码</label>
            <input type="password" v-model="userForm.password" required />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="userForm.role" required>
              <option value="teacher">教师</option>
              <option value="student">学生</option>
            </select>
          </div>
          <div class="error-message" v-if="errorMessage">{{ errorMessage }}</div>
          <div class="form-actions">
            <button type="button" @click="closeAddModal" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal" v-if="showEditModal">
      <div class="modal-content">
        <h3>编辑用户</h3>
        <form @submit.prevent="updateUser">
          <input type="hidden" v-model="userForm.id" />
          <div class="form-group">
            <label>用户名</label>
            <input type="text" v-model="userForm.username" required />
          </div>
          <div class="form-group">
            <label>姓名</label>
            <input type="text" v-model="userForm.name" required />
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input type="email" v-model="userForm.email" required />
          </div>
          <div class="form-group">
            <label>电话</label>
            <input type="tel" v-model="userForm.phone" required />
          </div>
          <div class="form-group">
            <label>角色</label>
            <select v-model="userForm.role" required>
              <option value="admin">管理员</option>
              <option value="teacher">教师</option>
              <option value="student">学生</option>
            </select>
          </div>
          <div class="form-group">
            <label>状态</label>
            <select v-model="userForm.status" required>
              <option value="active">激活</option>
              <option value="inactive">未激活</option>
            </select>
          </div>
          <div class="form-group">
            <label>新密码（留空则不修改）</label>
            <input type="password" v-model="userForm.password" />
          </div>
          <div class="error-message" v-if="errorMessage">{{ errorMessage }}</div>
          <div class="form-actions">
            <button type="button" @click="closeEditModal" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { systemApi } from '@/api'
import { getRoleText as getRoleTextUtil, getStatusText as getStatusTextUtil, formatDate } from '@/utils'

const users = ref([])
const currentTab = ref('all')
const showAddModal = ref(false)
const showEditModal = ref(false)
const errorMessage = ref('')

const tabs = [
  { key: 'pending', label: '待审核用户' },
  { key: 'active', label: '已激活用户' },
  { key: 'all', label: '所有用户' },
  { key: 'admin', label: '管理员' },
  { key: 'teacher', label: '教师' },
  { key: 'student', label: '学生' }
]

const userForm = ref({
  id: '',
  username: '',
  name: '',
  email: '',
  phone: '',
  password: '',
  role: 'student',
  status: 'active'
})

const getRoleText = (role) => getRoleTextUtil(role)
const getStatusText = (status) => getStatusTextUtil(status, 'user')

const filteredUsers = computed(() => {
  if (currentTab.value === 'pending') {
    return users.value.filter(u => u.status === 'pending')
  } else if (currentTab.value === 'active') {
    return users.value.filter(u => u.status === 'active')
  } else if (currentTab.value === 'admin') {
    return users.value.filter(u => u.role === 'admin')
  } else if (currentTab.value === 'teacher') {
    return users.value.filter(u => u.role === 'teacher')
  } else if (currentTab.value === 'student') {
    return users.value.filter(u => u.role === 'student')
  }
  return users.value
})

const switchTab = (tab) => {
  currentTab.value = tab
}

const loadUsers = async () => {
  try {
    users.value = await systemApi.getUsers()
  } catch (error) {
    console.error('加载用户失败:', error)
  }
}

const addUser = async () => {
  errorMessage.value = ''
  try {
    await systemApi.createUser(userForm.value)
    showAddModal.value = false
    resetForm()
    loadUsers()
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '添加用户失败'
  }
}

const openEditModal = (user) => {
  userForm.value = {
    id: user.id,
    username: user.username,
    name: user.name,
    email: user.email,
    phone: user.phone || '',
    password: '',
    role: user.role,
    status: user.status
  }
  showEditModal.value = true
}

const updateUser = async () => {
  errorMessage.value = ''
  try {
    const data = { ...userForm.value }
    if (!data.password) {
      delete data.password
    }
    await systemApi.updateUser(userForm.value.id, data)
    showEditModal.value = false
    resetForm()
    loadUsers()
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '更新用户失败'
  }
}

const deleteUser = async (userId) => {
  if (!confirm('确定要删除这个用户吗？')) return
  try {
    await systemApi.deleteUser(userId)
    loadUsers()
  } catch (error) {
    console.error('删除用户失败:', error)
  }
}

const approveUser = async (userId) => {
  if (!confirm('确定要通过这个用户的注册申请吗？')) return
  try {
    await systemApi.approveUser(userId)
    loadUsers()
  } catch (error) {
    console.error('审核用户失败:', error)
  }
}

const rejectUser = async (userId) => {
  if (!confirm('确定要拒绝这个用户的注册申请吗？')) return
  try {
    await systemApi.rejectUser(userId)
    loadUsers()
  } catch (error) {
    console.error('拒绝用户失败:', error)
  }
}

const closeAddModal = () => {
  showAddModal.value = false
  resetForm()
}

const closeEditModal = () => {
  showEditModal.value = false
  resetForm()
}

const resetForm = () => {
  userForm.value = {
    id: '',
    username: '',
    name: '',
    email: '',
    phone: '',
    password: '',
    role: 'student',
    status: 'active'
  }
  errorMessage.value = ''
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.users-page {
  max-width: 1400px;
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
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  font-size: 18px;
}

.card-body {
  padding: 20px;
}

.tabs {
  display: flex;
  gap: 5px;
  margin-bottom: 20px;
  border-bottom: 2px solid #e9ecef;
  padding-bottom: 0;
}

.tab-btn {
  padding: 12px 24px;
  border: none;
  background: transparent;
  cursor: pointer;
  font-size: 14px;
  color: #666;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
}

.tab-btn:hover {
  color: #333;
  background: #f8f9fa;
}

.tab-btn.active {
  color: #667eea;
  border-bottom-color: #667eea;
  font-weight: 600;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #e9ecef;
}

.data-table th {
  background: #f8f9fa;
  font-weight: 600;
}

.empty-cell {
  text-align: center;
  padding: 20px;
  color: #999;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  margin-right: 5px;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-success {
  background: #28a745;
  color: white;
}

.btn-warning {
  background: #ffc107;
  color: #333;
}

.btn-danger {
  background: #dc3545;
  color: white;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 25px;
  border-radius: 12px;
  width: 90%;
  max-width: 450px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-sizing: border-box;
}

.error-message {
  color: #dc3545;
  padding: 10px;
  background: #ffebee;
  border-radius: 4px;
  margin-bottom: 15px;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.form-actions .btn {
  flex: 1;
}
</style>
