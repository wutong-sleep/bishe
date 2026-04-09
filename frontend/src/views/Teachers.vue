<template>
  <div class="teachers-page">
    <div class="card">
      <div class="card-header">
        <h2>👨‍🏫 教师管理</h2>
        <button @click="showAddModal = true" class="btn btn-primary">新增教师</button>
      </div>
      <div class="card-body">
        <div class="search-bar">
          <input type="text" v-model="searchKeyword" placeholder="搜索教师工号或姓名..." @input="handleSearch" />
          <select v-model="sortBy" @change="handleSort">
            <option value="">默认排序</option>
            <option value="teacher_id">按工号排序</option>
            <option value="name">按姓名排序</option>
            <option value="email">按邮箱排序</option>
          </select>
        </div>

        <table class="data-table">
          <thead>
            <tr>
              <th><input type="checkbox" v-model="selectAll" @change="toggleSelectAll" /></th>
              <th>序号</th>
              <th>教师工号</th>
              <th>教师姓名</th>
              <th>性别</th>
              <th>职称</th>
              <th>手机</th>
              <th>邮箱</th>
              <th>照片</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(teacher, index) in filteredTeachers" :key="teacher.id">
              <td><input type="checkbox" :value="teacher.id" v-model="selectedIds" /></td>
              <td>{{ (currentPage - 1) * pageSize + index + 1 }}</td>
              <td>{{ teacher.teacher_id || '-' }}</td>
              <td>{{ teacher.name }}</td>
              <td>{{ teacher.gender || '-' }}</td>
              <td>{{ teacher.title || '-' }}</td>
              <td>{{ teacher.phone || '-' }}</td>
              <td>{{ teacher.email || '-' }}</td>
              <td>
                <img v-if="teacher.photo" :src="teacher.photo" class="photo-thumb" alt="教师照片" />
                <span v-else>-</span>
              </td>
              <td>
                <button @click="viewTeacher(teacher)" class="btn btn-sm btn-info">详情</button>
                <button @click="editTeacher(teacher)" class="btn btn-sm btn-warning">修改</button>
                <button @click="deleteTeacher(teacher.id)" class="btn btn-sm btn-danger">删除</button>
              </td>
            </tr>
            <tr v-if="filteredTeachers.length === 0">
              <td colspan="10" class="empty-cell">暂无教师数据</td>
            </tr>
          </tbody>
        </table>

        <div class="table-footer" v-if="totalPages > 1">
          <div class="batch-actions" v-if="selectedIds.length > 0">
            <span>已选 {{ selectedIds.length }} 项</span>
            <button @click="batchDelete" class="btn btn-sm btn-danger">批量删除</button>
          </div>
          <div class="pagination">
            <button @click="prevPage" :disabled="currentPage === 1">上一页</button>
            <span>{{ currentPage }} / {{ totalPages }}</span>
            <button @click="nextPage" :disabled="currentPage === totalPages">下一页</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 新增/编辑模态框 -->
    <div class="modal" v-if="showAddModal || showEditModal" @click.self="closeModal">
      <div class="modal-content modal-large">
        <h3>{{ showAddModal ? '新增教师' : '编辑教师' }}</h3>
        <form @submit.prevent="saveTeacher">
          <input type="hidden" v-model="teacherForm.id" />
          <div class="form-grid">
            <div class="form-group">
              <label>教师工号 <span class="required">*</span></label>
              <input type="text" v-model="teacherForm.teacher_id" required placeholder="自动生成或手动输入" />
            </div>
            <div class="form-group">
              <label>教师姓名 <span class="required">*</span></label>
              <input type="text" v-model="teacherForm.name" required />
            </div>
            <div class="form-group">
              <label>性别</label>
              <select v-model="teacherForm.gender">
                <option value="">请选择</option>
                <option value="男">男</option>
                <option value="女">女</option>
              </select>
            </div>
            <div class="form-group">
              <label>职称</label>
              <select v-model="teacherForm.title">
                <option value="">请选择</option>
                <option value="教授">教授</option>
                <option value="副教授">副教授</option>
                <option value="讲师">讲师</option>
                <option value="助教">助教</option>
              </select>
            </div>
            <div class="form-group">
              <label>手机号</label>
              <input type="tel" v-model="teacherForm.phone" />
            </div>
            <div class="form-group">
              <label>邮箱 <span class="required">*</span></label>
              <input type="email" v-model="teacherForm.email" required />
            </div>
            <div class="form-group full-width">
              <label>用户名 <span class="required">*</span></label>
              <input type="text" v-model="teacherForm.username" required />
            </div>
            <div class="form-group full-width">
              <label>密码 <span class="required">*</span></label>
              <input type="password" v-model="teacherForm.password" :placeholder="showAddModal ? '请输入密码' : '留空则不修改'" />
            </div>
            <div class="form-group full-width">
              <label>照片</label>
              <div class="upload-area">
                <input type="file" ref="photoInput" @change="handlePhotoUpload" accept="image/*" style="display: none;" />
                <img v-if="teacherForm.photo" :src="teacherForm.photo" class="preview-image" alt="预览" />
                <button type="button" @click="$refs.photoInput.click()" class="btn btn-secondary btn-sm">
                  {{ teacherForm.photo ? '更换照片' : '上传照片' }}
                </button>
              </div>
            </div>
          </div>
          <div class="error-message" v-if="errorMessage">{{ errorMessage }}</div>
          <div class="form-actions">
            <button type="button" @click="closeModal" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 详情模态框 -->
    <div class="modal" v-if="showDetailModal" @click.self="showDetailModal = false">
      <div class="modal-content modal-large">
        <h3>教师详情</h3>
        <div class="detail-content">
          <div class="detail-item">
            <label>教师工号：</label>
            <span>{{ currentTeacher?.teacher_id || '-' }}</span>
          </div>
          <div class="detail-item">
            <label>教师姓名：</label>
            <span>{{ currentTeacher?.name }}</span>
          </div>
          <div class="detail-item">
            <label>性别：</label>
            <span>{{ currentTeacher?.gender || '-' }}</span>
          </div>
          <div class="detail-item">
            <label>职称：</label>
            <span>{{ currentTeacher?.title || '-' }}</span>
          </div>
          <div class="detail-item">
            <label>手机：</label>
            <span>{{ currentTeacher?.phone || '-' }}</span>
          </div>
          <div class="detail-item">
            <label>邮箱：</label>
            <span>{{ currentTeacher?.email }}</span>
          </div>
          <div class="detail-item">
            <label>照片：</label>
            <img v-if="currentTeacher?.photo" :src="currentTeacher.photo" class="detail-photo" alt="教师照片" />
            <span v-else>未上传</span>
          </div>
          <div class="detail-item">
            <label>创建时间：</label>
            <span>{{ formatDate(currentTeacher?.created_at) }}</span>
          </div>
        </div>
        <div class="form-actions">
          <button @click="showDetailModal = false" class="btn btn-secondary">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { systemApi } from '@/api'
import { formatDate } from '@/utils'

const teachers = ref([])
const searchKeyword = ref('')
const sortBy = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const selectedIds = ref([])
const selectAll = ref(false)

const showAddModal = ref(false)
const showEditModal = ref(false)
const showDetailModal = ref(false)
const currentTeacher = ref(null)
const errorMessage = ref('')

const photoInput = ref(null)

const teacherForm = ref({
  id: '',
  username: '',
  name: '',
  email: '',
  phone: '',
  gender: '',
  title: '',
  teacher_id: '',
  password: '',
  photo: '',
  role: 'teacher'
})

const filteredTeachers = computed(() => {
  let result = teachers.value.filter(t => t.role === 'teacher')

  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    result = result.filter(t =>
      (t.teacher_id && t.teacher_id.toLowerCase().includes(keyword)) ||
      t.name.toLowerCase().includes(keyword)
    )
  }

  if (sortBy.value) {
    result.sort((a, b) => {
      const aVal = a[sortBy.value] || ''
      const bVal = b[sortBy.value] || ''
      return aVal.localeCompare(bVal)
    })
  }

  return result
})

const totalPages = computed(() => Math.ceil(filteredTeachers.value.length / pageSize.value))

const loadTeachers = async () => {
  try {
    teachers.value = await systemApi.getUsers()
  } catch (error) {
    console.error('加载教师列表失败:', error)
  }
}

const handleSearch = () => {
  currentPage.value = 1
}

const handleSort = () => {
  currentPage.value = 1
}

const toggleSelectAll = () => {
  if (selectAll.value) {
    selectedIds.value = filteredTeachers.value.map(t => t.id)
  } else {
    selectedIds.value = []
  }
}

const prevPage = () => {
  if (currentPage.value > 1) currentPage.value--
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) currentPage.value++
}

const viewTeacher = (teacher) => {
  currentTeacher.value = teacher
  showDetailModal.value = true
}

const editTeacher = (teacher) => {
  teacherForm.value = {
    id: teacher.id,
    username: teacher.username,
    name: teacher.name,
    email: teacher.email,
    phone: teacher.phone || '',
    gender: teacher.gender || '',
    title: teacher.title || '',
    teacher_id: teacher.teacher_id || '',
    password: '',
    photo: teacher.photo || '',
    role: 'teacher'
  }
  showEditModal.value = true
}

const deleteTeacher = async (id) => {
  if (!confirm('确定要删除这位教师吗？')) return
  try {
    await systemApi.deleteUser(id)
    loadTeachers()
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败')
  }
}

const batchDelete = async () => {
  if (!confirm(`确定要删除选中的 ${selectedIds.value.length} 位教师吗？`)) return
  try {
    for (const id of selectedIds.value) {
      await systemApi.deleteUser(id)
    }
    selectedIds.value = []
    selectAll.value = false
    loadTeachers()
  } catch (error) {
    console.error('批量删除失败:', error)
    alert('批量删除失败')
  }
}

const handlePhotoUpload = (event) => {
  const file = event.target.files[0]
  if (file) {
    const reader = new FileReader()
    reader.onload = (e) => {
      teacherForm.value.photo = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const saveTeacher = async () => {
  errorMessage.value = ''
  try {
    if (showAddModal.value) {
      if (!teacherForm.value.teacher_id) {
        teacherForm.value.teacher_id = Date.now().toString()
      }
      await systemApi.createUser(teacherForm.value)
    } else {
      const data = { ...teacherForm.value }
      if (!data.password) delete data.password
      await systemApi.updateUser(data.id, data)
    }
    closeModal()
    loadTeachers()
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || '保存失败'
  }
}

const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  resetForm()
}

const resetForm = () => {
  teacherForm.value = {
    id: '',
    username: '',
    name: '',
    email: '',
    phone: '',
    gender: '',
    title: '',
    teacher_id: '',
    password: '',
    photo: '',
    role: 'teacher'
  }
  errorMessage.value = ''
}

onMounted(() => {
  loadTeachers()
})
</script>

<style scoped>
.teachers-page {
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
  color: #333;
}

.card-body {
  padding: 20px;
}

.search-bar {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
}

.search-bar input {
  flex: 1;
  max-width: 400px;
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
}

.search-bar select {
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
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
  font-size: 13px;
}

.data-table td {
  font-size: 14px;
}

.empty-cell {
  text-align: center;
  padding: 30px;
  color: #999;
}

.photo-thumb {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
}

.table-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #e9ecef;
}

.batch-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #666;
}

.pagination {
  display: flex;
  gap: 10px;
  align-items: center;
}

.pagination button {
  padding: 6px 16px;
  border: 1px solid #ddd;
  background: white;
  border-radius: 6px;
  cursor: pointer;
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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
  padding: 30px;
  border-radius: 12px;
  width: 90%;
  max-width: 600px;
  max-height: 85vh;
  overflow-y: auto;
}

.modal-large {
  max-width: 800px;
}

.modal-content h3 {
  margin: 0 0 25px 0;
  font-size: 20px;
  color: #333;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.form-grid .full-width {
  grid-column: 1 / -1;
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

.required {
  color: #dc3545;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
}

.upload-area {
  display: flex;
  align-items: center;
  gap: 15px;
}

.preview-image {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  object-fit: cover;
  border: 2px solid #ddd;
}

.detail-content {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 25px;
}

.detail-item {
  display: flex;
  gap: 10px;
}

.detail-item label {
  font-weight: 500;
  color: #666;
  min-width: 80px;
}

.detail-item span {
  color: #333;
}

.detail-photo {
  width: 100px;
  height: 120px;
  border-radius: 8px;
  object-fit: cover;
  border: 2px solid #ddd;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  margin-right: 5px;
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

.btn-info {
  background: #17a2b8;
  color: white;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.error-message {
  color: #dc3545;
  padding: 12px 15px;
  background: #ffebee;
  border-radius: 6px;
  margin-bottom: 15px;
  font-size: 14px;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid #e9ecef;
}

.form-actions .btn {
  min-width: 100px;
}
</style>
