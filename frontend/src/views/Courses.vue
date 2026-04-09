<template>
  <div class="courses-page">
    <div class="card">
      <div class="card-header">
        <h2>课程列表</h2>
        <button v-if="authStore.isAdmin" @click="showAddModal = true" class="btn btn-primary">添加课程</button>
      </div>
      <div class="card-body">
        <div class="search-bar">
          <input type="text" v-model="searchKeyword" placeholder="搜索课程名称..." @input="handleSearch" />
          <select v-model="filterDay" @change="handleFilter">
            <option value="">全部上课日</option>
            <option value="星期一">星期一</option>
            <option value="星期二">星期二</option>
            <option value="星期三">星期三</option>
            <option value="星期四">星期四</option>
            <option value="星期五">星期五</option>
          </select>
        </div>

        <table class="data-table">
          <thead>
            <tr>
              <th>班级名称</th>
              <th>课程号</th>
              <th>课程名称</th>
              <th>课程类别</th>
              <th>周次</th>
              <th>上课日</th>
              <th>节次</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="course in filteredCourses" :key="course.id">
              <td>{{ course.class_name || '-' }}</td>
              <td>{{ course.course_code }}</td>
              <td>{{ course.course_name }}</td>
              <td>{{ course.course_category || '-' }}</td>
              <td v-if="course.week_number">第{{ course.week_number }}周</td>
              <td v-else>-</td>
              <td>{{ course.class_day || '-' }}</td>
              <td>{{ course.class_period || '-' }}</td>
              <td>
                <router-link :to="`/attendance?course_id=${course.id}`" class="btn btn-sm btn-primary">考勤管理</router-link>
                <button v-if="authStore.isAdmin || authStore.isTeacher" @click="openEditModal(course)" class="btn btn-sm btn-warning">编辑</button>
                <button v-if="authStore.isAdmin" @click="deleteCourse(course.id)" class="btn btn-sm btn-danger">删除</button>
                <button v-if="authStore.isTeacher" @click="openStudentManagement(course)" class="btn btn-sm btn-info">学生管理</button>
              </td>
            </tr>
            <tr v-if="filteredCourses.length === 0">
              <td colspan="8" class="empty-cell">暂无课程</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="modal" v-if="showAddModal">
      <div class="modal-content modal-large">
        <h3>添加课程</h3>
        <form @submit.prevent="addCourse">
          <div class="form-grid">
            <div class="form-group">
              <label>班级名称</label>
              <select v-model="courseForm.class_id">
                <option value="">请选择班级（可选）</option>
                <option v-for="cls in classes" :key="cls.id" :value="cls.id">{{ cls.class_name || cls.banji }}</option>
              </select>
            </div>
            <div class="form-group">
              <label>课程号</label>
              <input type="text" v-model="courseForm.course_code" placeholder="自动生成或手动输入" />
            </div>
            <div class="form-group">
              <label>课程名称 <span class="required">*</span></label>
              <input type="text" v-model="courseForm.course_name" required />
            </div>
            <div class="form-group">
              <label>课程类别</label>
              <select v-model="courseForm.course_category">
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
              <input type="number" v-model="courseForm.week_number" min="1" max="20" placeholder="1-20" />
            </div>
            <div class="form-group">
              <label>上课日</label>
              <select v-model="courseForm.class_day">
                <option value="">请选择</option>
                <option value="星期一">星期一</option>
                <option value="星期二">星期二</option>
                <option value="星期三">星期三</option>
                <option value="星期四">星期四</option>
                <option value="星期五">星期五</option>
              </select>
            </div>
            <div class="form-group">
              <label>节次</label>
              <select v-model="courseForm.class_period">
                <option value="">请选择</option>
                <option value="第1-2节">第1-2节</option>
                <option value="第3-4节">第3-4节</option>
                <option value="第5-6节">第5-6节</option>
                <option value="第7-8节">第7-8节</option>
                <option value="第9-10节">第9-10节</option>
              </select>
            </div>
            <div class="form-group">
              <label>上课地点</label>
              <input type="text" v-model="courseForm.class_room" placeholder="如：教学楼A301" />
            </div>
            <div class="form-group">
              <label>学分</label>
              <input type="number" step="0.5" v-model="courseForm.credit" required />
            </div>
            <div class="form-group">
              <label>教师ID</label>
              <input type="number" v-model="courseForm.teacher_id" required />
            </div>
          </div>
          <div class="form-actions">
            <button type="button" @click="showAddModal = false" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal" v-if="showEditModal">
      <div class="modal-content modal-large">
        <h3>编辑课程</h3>
        <form @submit.prevent="updateCourse">
          <input type="hidden" v-model="courseForm.id" />
          <div class="form-grid">
            <div class="form-group">
              <label>班级名称</label>
              <select v-model="courseForm.class_id">
                <option value="">未关联班级</option>
                <option v-for="cls in classes" :key="cls.id" :value="cls.id">{{ cls.class_name || cls.banji }}</option>
              </select>
            </div>
            <div class="form-group">
              <label>课程号</label>
              <input type="text" v-model="courseForm.course_code" required disabled />
            </div>
            <div class="form-group">
              <label>课程名称 <span class="required">*</span></label>
              <input type="text" v-model="courseForm.course_name" required />
            </div>
            <div class="form-group">
              <label>课程类别</label>
              <select v-model="courseForm.course_category">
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
              <input type="number" v-model="courseForm.week_number" min="1" max="20" />
            </div>
            <div class="form-group">
              <label>上课日</label>
              <select v-model="courseForm.class_day">
                <option value="">请选择</option>
                <option value="星期一">星期一</option>
                <option value="星期二">星期二</option>
                <option value="星期三">星期三</option>
                <option value="星期四">星期四</option>
                <option value="星期五">星期五</option>
              </select>
            </div>
            <div class="form-group">
              <label>节次</label>
              <select v-model="courseForm.class_period">
                <option value="">请选择</option>
                <option value="第1-2节">第1-2节</option>
                <option value="第3-4节">第3-4节</option>
                <option value="第5-6节">第5-6节</option>
                <option value="第7-8节">第7-8节</option>
                <option value="第9-10节">第9-10节</option>
              </select>
            </div>
            <div class="form-group">
              <label>上课地点</label>
              <input type="text" v-model="courseForm.class_room" />
            </div>
            <div class="form-group">
              <label>学分</label>
              <input type="number" step="0.5" v-model="courseForm.credit" required />
            </div>
            <div class="form-group">
              <label>教师ID</label>
              <input type="number" v-model="courseForm.teacher_id" required />
            </div>
          </div>
          <div class="form-actions">
            <button type="button" @click="showEditModal = false" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal" v-if="showStudentModal">
      <div class="modal-content modal-large">
        <h3>学生管理 - {{ currentCourse?.course_name }}</h3>
        <div class="add-student-form">
          <input type="number" v-model="addStudentId" placeholder="学生ID" />
          <button @click="addStudent" class="btn btn-success">添加</button>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>学生ID</th>
              <th>学生姓名</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in courseStudents" :key="student.id">
              <td>{{ student.id }}</td>
              <td>{{ student.name }}</td>
              <td>
                <button @click="removeStudent(student.id)" class="btn btn-sm btn-danger">删除</button>
              </td>
            </tr>
            <tr v-if="courseStudents.length === 0">
              <td colspan="3" class="empty-cell">暂无学生</td>
            </tr>
          </tbody>
        </table>
        <div class="form-actions">
          <button @click="showStudentModal = false" class="btn btn-secondary">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { courseApi } from '@/api'

const authStore = useAuthStore()

const courses = ref([])
const classes = ref([])
const courseStudents = ref([])
const searchKeyword = ref('')
const filterDay = ref('')
const showAddModal = ref(false)
const showEditModal = ref(false)
const showStudentModal = ref(false)
const currentCourse = ref(null)
const addStudentId = ref('')

const courseForm = ref({
  id: '',
  course_name: '',
  course_code: '',
  teacher_id: '',
  credit: '',
  class_time: '',
  class_room: '',
  class_id: '',
  course_category: '',
  week_number: null,
  class_day: '',
  class_period: ''
})

const filteredCourses = computed(() => {
  let result = courses.value

  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    result = result.filter(c =>
      c.course_name?.toLowerCase().includes(keyword) ||
      c.class_name?.toLowerCase().includes(keyword)
    )
  }

  if (filterDay.value) {
    result = result.filter(c => c.class_day === filterDay.value)
  }

  return result
})

const loadClasses = async () => {
  try {
    const response = await fetch('/api/classes', {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
    })
    if (response.ok) {
      classes.value = await response.json()
    }
  } catch (error) {
    console.error('加载班级失败:', error)
  }
}

const handleSearch = () => {}
const handleFilter = () => {}

const loadCourses = async () => {
  try {
    const user = authStore.user
    if (authStore.isAdmin) {
      courses.value = await courseApi.getCourses()
    } else if (authStore.isTeacher) {
      courses.value = await courseApi.getTeacherCourses(user.id)
    } else if (authStore.isStudent) {
      courses.value = await courseApi.getStudentCourses(user.id)
    }
  } catch (error) {
    console.error('加载课程失败:', error)
  }
}

const addCourse = async () => {
  try {
    if (!courseForm.value.course_code) {
      courseForm.value.course_code = Date.now().toString()
    }

    const data = {
      ...courseForm.value,
      class_time: `${courseForm.value.class_day || ''} ${courseForm.value.class_period || ''}`
    }

    await courseApi.createCourse(data)
    showAddModal.value = false
    resetForm()
    loadCourses()
  } catch (error) {
    console.error('添加课程失败:', error)
    alert('添加失败')
  }
}

const openEditModal = (course) => {
  courseForm.value = { ...course }
  showEditModal.value = true
}

const updateCourse = async () => {
  try {
    const data = {
      ...courseForm.value,
      class_time: `${courseForm.value.class_day || ''} ${courseForm.value.class_period || ''}`
    }
    await courseApi.updateCourse(courseForm.value.id, data)
    showEditModal.value = false
    resetForm()
    loadCourses()
  } catch (error) {
    console.error('更新课程失败:', error)
  }
}

const deleteCourse = async (courseId) => {
  if (!confirm('确定要删除这门课程吗？')) return
  try {
    await courseApi.deleteCourse(courseId)
    loadCourses()
  } catch (error) {
    console.error('删除课程失败:', error)
  }
}

const openStudentManagement = async (course) => {
  currentCourse.value = course
  showStudentModal.value = true
  await loadCourseStudents(course.id)
}

const loadCourseStudents = async (courseId) => {
  try {
    const students = await courseApi.getCourseStudents(courseId)
    courseStudents.value = students
  } catch (error) {
    console.error('加载学生列表失败:', error)
  }
}

const addStudent = async () => {
  if (!addStudentId.value || !currentCourse.value) return
  try {
    await courseApi.addStudentToCourse(currentCourse.value.id, parseInt(addStudentId.value))
    addStudentId.value = ''
    await loadCourseStudents(currentCourse.value.id)
  } catch (error) {
    console.error('添加学生失败:', error)
    alert('添加失败')
  }
}

const removeStudent = async (studentId) => {
  if (!confirm('确定要将这个学生从课程中移除吗？')) return
  try {
    await courseApi.removeStudentFromCourse(currentCourse.value.id, studentId)
    await loadCourseStudents(currentCourse.value.id)
  } catch (error) {
    console.error('移除学生失败:', error)
  }
}

const resetForm = () => {
  courseForm.value = {
    id: '',
    course_name: '',
    course_code: '',
    teacher_id: '',
    credit: '',
    class_time: '',
    class_room: '',
    class_id: '',
    course_category: '',
    week_number: null,
    class_day: '',
    class_period: ''
  }
}

onMounted(() => {
  loadCourses()
  loadClasses()
})
</script>

<style scoped>
.courses-page {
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

.btn-info {
  background: #17a2b8;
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

.modal-large {
  max-width: 700px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.required {
  color: #dc3545;
}

.modal-content {
  max-height: 80vh;
  overflow-y: auto;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-sizing: border-box;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.form-actions .btn {
  flex: 1;
}

.add-student-form {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.add-student-form input {
  flex: 1;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 8px;
}
</style>
