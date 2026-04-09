<template>
  <div class="classes-page">
    <div class="card">
      <div class="card-header">
        <h2>🏫 班级信息管理</h2>
        <button @click="showAddModal = true" class="btn btn-primary">新增班级</button>
      </div>
      <div class="card-body">
        <table class="data-table">
          <thead>
            <tr>
              <th>序号</th>
              <th>班级号</th>
              <th>班级名称</th>
              <th>班级图片</th>
              <th>所属院系</th>
              <th>所属专业</th>
              <th>班主任</th>
              <th>班级人数</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(classItem, index) in classes" :key="classItem.id">
              <td>{{ index + 1 }}</td>
              <td>{{ classItem.class_code || '-' }}</td>
              <td>{{ classItem.class_name || classItem.banji }}</td>
              <td>
                <img v-if="classItem.image_url" :src="classItem.image_url" class="image-thumb" alt="班级图片" />
                <span v-else>-</span>
              </td>
              <td>{{ classItem.department || '-' }}</td>
              <td>{{ classItem.major || '-' }}</td>
              <td>{{ classItem.head_teacher || classItem.banzhuren }}</td>
              <td>{{ classItem.student_count || classItem.renshu || 0 }}</td>
              <td>
                <button @click="scheduleCourse(classItem)" class="btn btn-sm btn-info">排课程表</button>
                <button @click="editClass(classItem)" class="btn btn-sm btn-warning">编辑</button>
                <button @click="deleteClass(classItem.id)" class="btn btn-sm btn-danger">删除</button>
              </td>
            </tr>
            <tr v-if="classes.length === 0">
              <td colspan="9" class="empty-cell">暂无班级数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 新增/编辑模态框 -->
    <div class="modal" v-if="showAddModal || showEditModal" @click.self="closeModal">
      <div class="modal-content modal-large">
        <h3>{{ showAddModal ? '新增班级' : '编辑班级' }}</h3>
        <form @submit.prevent="saveClass">
          <input type="hidden" v-model="classForm.id" />
          <div class="form-grid">
            <div class="form-group">
              <label>班级号 <span class="required">*</span></label>
              <input type="text" v-model="classForm.class_code" :disabled="showEditModal" placeholder="自动生成或手动输入" />
            </div>
            <div class="form-group">
              <label>班级名称 <span class="required">*</span></label>
              <input type="text" v-model="classForm.class_name" required placeholder="如：计算机2401班" />
            </div>
            <div class="form-group">
              <label>所属院系</label>
              <select v-model="classForm.department">
                <option value="">请选择</option>
                <option value="计算机学院">计算机学院</option>
                <option value="电子信息学院">电子信息学院</option>
                <option value="数学与统计学院">数学与统计学院</option>
                <option value="物理学院">物理学院</option>
                <option value="化学化工学院">化学化工学院</option>
                <option value="外国语学院">外国语学院</option>
                <option value="经济管理学院">经济管理学院</option>
                <option value="法学院">法学院</option>
              </select>
            </div>
            <div class="form-group">
              <label>所属专业</label>
              <input type="text" v-model="classForm.major" list="majorList" placeholder="输入或选择专业" />
              <datalist id="majorList">
                <option value="计算机科学与技术"></option>
                <option value="软件工程"></option>
                <option value="人工智能"></option>
                <option value="数据科学"></option>
                <option value="网络工程"></option>
                <option value="信息安全"></option>
                <option value="电子信息工程"></option>
                <option value="通信工程"></option>
                <option value="数学与应用数学"></option>
                <option value="英语"></option>
                <option value="工商管理"></option>
              </datalist>
            </div>
            <div class="form-group">
              <label>班主任</label>
              <input type="text" v-model="classForm.head_teacher" placeholder="输入班主任姓名" />
            </div>
            <div class="form-group">
              <label>班级人数</label>
              <input type="number" v-model="classForm.student_count" min="0" placeholder="0" />
            </div>
            <div class="form-group full-width">
              <label>班级图片</label>
              <div class="upload-area">
                <input type="file" ref="imageInput" @change="handleImageUpload" accept="image/*" style="display: none;" />
                <img v-if="classForm.image_url" :src="classForm.image_url" class="preview-image" alt="预览" />
                <button type="button" @click="$refs.imageInput.click()" class="btn btn-secondary btn-sm">
                  {{ classForm.image_url ? '更换图片' : '上传图片' }}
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

    <!-- 排课程表模态框 -->
    <div class="modal" v-if="showScheduleModal" @click.self="showScheduleModal = false">
      <div class="modal-content modal-extra-large">
        <h3>排课程表 - {{ currentClass?.class_name || currentClass?.banji }}</h3>

        <div class="schedule-section">
          <div class="add-course-form">
            <h4>添加课程到班级</h4>
            <div class="form-grid-3">
              <div class="form-group">
                <label>课程名称 <span class="required">*</span></label>
                <input type="text" v-model="scheduleForm.course_name" required />
              </div>
              <div class="form-group">
                <label>课程类别</label>
                <select v-model="scheduleForm.course_category">
                  <option value="">请选择</option>
                  <option value="理科">理科</option>
                  <option value="文科">文科</option>
                  <option value="工科">工科</option>
                  <option value="公共课">公共课</option>
                  <option value="选修课">选修课</option>
                </select>
              </div>
              <div class="form-group">
                <label>周次</label>
                <input type="number" v-model="scheduleForm.week_number" min="1" max="20" placeholder="1-20" />
              </div>
              <div class="form-group">
                <label>上课日</label>
                <select v-model="scheduleForm.class_day">
                  <option value="">请选择</option>
                  <option value="星期一">星期一</option>
                  <option value="星期二">星期二</option>
                  <option value="星期三">星期三</option>
                  <option value="星期四">星期四</option>
                  <option value="星期五">星期五</option>
                  <option value="星期六">星期六</option>
                  <option value="星期日">星期日</option>
                </select>
              </div>
              <div class="form-group">
                <label>节次</label>
                <select v-model="scheduleForm.class_period">
                  <option value="">请选择</option>
                  <option value="第1-2节">第1-2节</option>
                  <option value="第3-4节">第3-4节</option>
                  <option value="第5-6节">第5-6节</option>
                  <option value="第7-8节">第7-8节</option>
                  <option value="第9-10节">第9-10节</option>
                </select>
              </div>
              <div class="form-group">
                <label>教师工号</label>
                <input type="text" v-model="scheduleForm.teacher_id" placeholder="输入教师工号" />
              </div>
              <div class="form-group full-width">
                <label>上课地点</label>
                <input type="text" v-model="scheduleForm.class_room" placeholder="如：教学楼A301" />
              </div>
            </div>
            <button @click="addClassCourse" class="btn btn-success" style="margin-top: 15px;">添加课程</button>
          </div>

          <div class="course-list-section" v-if="classCourses.length > 0">
            <h4>已安排的课程</h4>
            <table class="data-table">
              <thead>
                <tr>
                  <th>课程名称</th>
                  <th>课程类别</th>
                  <th>周次</th>
                  <th>上课日</th>
                  <th>节次</th>
                  <th>上课地点</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(course, index) in classCourses" :key="index">
                  <td>{{ course.course_name }}</td>
                  <td>{{ course.course_category || '-' }}</td>
                  <td>第{{ course.week_number }}周</td>
                  <td>{{ course.class_day }}</td>
                  <td>{{ course.class_period }}</td>
                  <td>{{ course.class_room || '-' }}</td>
                  <td>
                    <button @click="removeClassCourse(index)" class="btn btn-sm btn-danger">移除</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="form-actions">
          <button @click="showScheduleModal = false" class="btn btn-secondary">关闭</button>
          <button @click="saveSchedule" class="btn btn-primary">保存排课</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { systemApi, courseApi } from '@/api'

const classes = ref([])
const showAddModal = ref(false)
const showEditModal = ref(false)
const showScheduleModal = ref(false)
const currentClass = ref(null)
const errorMessage = ref('')
const imageInput = ref(null)

const classForm = ref({
  id: '',
  class_code: '',
  class_name: '',
  department: '',
  major: '',
  head_teacher: '',
  student_count: 0,
  image_url: '',
  renshu: '0',
  banzhuren: '',
  lianxidianhua: '',
  banjiweizhi: ''
})

const scheduleForm = ref({
  course_name: '',
  course_category: '',
  week_number: null,
  class_day: '',
  class_period: '',
  teacher_id: '',
  class_room: ''
})

const classCourses = ref([])

const loadClasses = async () => {
  try {
    const response = await fetch('/api/classes', {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
    })
    if (response.ok) {
      classes.value = await response.json()
    }
  } catch (error) {
    console.error('加载班级列表失败:', error)
  }
}

const handleImageUpload = (event) => {
  const file = event.target.files[0]
  if (file) {
    const reader = new FileReader()
    reader.onload = (e) => {
      classForm.value.image_url = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

const saveClass = async () => {
  errorMessage.value = ''
  try {
    if (showAddModal.value) {
      if (!classForm.value.class_code) {
        classForm.value.class_code = Date.now().toString()
      }

      const response = await fetch('/api/classes', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          ...classForm.value,
          renshu: classForm.value.student_count?.toString() || '0',
          banzhuren: classForm.value.head_teacher || '',
          lianxidianhua: '',
          banjiweizhi: ''
        })
      })

      if (!response.ok) throw new Error('创建失败')
    } else {
      await fetch(`/api/classes/${classForm.value.id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify(classForm.value)
      })
    }

    closeModal()
    loadClasses()
  } catch (error) {
    errorMessage.value = error.message || '保存失败'
  }
}

const editClass = (classItem) => {
  classForm.value = {
    id: classItem.id,
    class_code: classItem.class_code || '',
    class_name: classItem.class_name || classItem.banji,
    department: classItem.department || '',
    major: classItem.major || '',
    head_teacher: classItem.head_teacher || classItem.banzhuren || '',
    student_count: classItem.student_count || parseInt(classItem.renshu) || 0,
    image_url: classItem.image_url || '',
    renshu: classItem.renshu || '0',
    banzhuren: classItem.banzhuren || '',
    lianxidianhua: classItem.lianxidianhua || '',
    banjiweizhi: classItem.banjiweizhi || ''
  }
  showEditModal.value = true
}

const deleteClass = async (id) => {
  if (!confirm('确定要删除这个班级吗？')) return
  try {
    await fetch(`/api/classes/${id}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
    })
    loadClasses()
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败')
  }
}

const scheduleCourse = (classItem) => {
  currentClass.value = classItem
  classCourses.value = []
  showScheduleModal.value = true
}

const addClassCourse = () => {
  if (!scheduleForm.value.course_name) {
    alert('请填写课程名称')
    return
  }

  classCourses.value.push({
    ...scheduleForm.value,
    course_code: Date.now().toString()
  })

  scheduleForm.value = {
    course_name: '',
    course_category: '',
    week_number: null,
    class_day: '',
    class_period: '',
    teacher_id: '',
    class_room: ''
  }
}

const removeClassCourse = (index) => {
  classCourses.value.splice(index, 1)
}

const saveSchedule = async () => {
  try {
    for (const course of classCourses.value) {
      await courseApi.createCourse({
        ...course,
        class_id: currentClass.value.id,
        credit: 2.0,
        class_time: `${course.class_day} ${course.class_period}`,
        teacher_id: parseInt(course.teacher_id) || 1
      })
    }

    alert(`成功为班级"${currentClass.value.class_name}"安排了${classCourses.value.length}门课程`)
    showScheduleModal.value = false
  } catch (error) {
    console.error('保存排课失败:', error)
    alert('保存失败')
  }
}

const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  resetForm()
}

const resetForm = () => {
  classForm.value = {
    id: '',
    class_code: '',
    class_name: '',
    department: '',
    major: '',
    head_teacher: '',
    student_count: 0,
    image_url: '',
    renshu: '0',
    banzhuren: '',
    lianxidianhua: '',
    banjiweizhi: ''
  }
  errorMessage.value = ''
}

onMounted(() => {
  loadClasses()
})
</script>

<style scoped>
.classes-page {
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

.image-thumb {
  width: 50px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid #ddd;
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
  max-height: 85vh;
  overflow-y: auto;
}

.modal-large {
  max-width: 800px;
}

.modal-extra-large {
  max-width: 1100px;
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

.form-grid-3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.form-grid .full-width,
.form-grid-3 .full-width {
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
  width: 120px;
  height: 90px;
  object-fit: cover;
  border-radius: 8px;
  border: 2px solid #ddd;
}

.schedule-section {
  margin-bottom: 25px;
}

.schedule-section h4 {
  margin: 0 0 15px 0;
  font-size: 16px;
  color: #555;
}

.add-course-form {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 20px;
}

.course-list-section {
  margin-top: 20px;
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
