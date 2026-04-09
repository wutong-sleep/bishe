<template>
  <div class="stats-page">
    <div class="card" v-if="authStore.isStudent">
      <div class="card-header">
        <h2>我的考勤统计</h2>
      </div>
      <div class="card-body">
        <form @submit.prevent="loadStudentStats" class="query-form">
          <div class="form-group">
            <label>选择课程（可选）</label>
            <select v-model="studentQueryForm.courseId">
              <option value="">全部课程</option>
              <option v-for="course in courses" :key="course.id" :value="course.id">
                {{ course.course_name }}
              </option>
            </select>
          </div>
          <button type="submit" class="btn btn-primary">查询</button>
        </form>
      </div>
    </div>

    <div class="card" v-if="authStore.isTeacher || authStore.isAdmin">
      <div class="card-header">
        <h2>统计查询</h2>
      </div>
      <div class="card-body">
        <form @submit.prevent="loadTeacherStats" class="query-form">
          <div class="form-group">
            <label>统计类型</label>
            <select v-model="teacherQueryForm.type">
              <option value="course">课程考勤统计</option>
              <option value="students">课程学生统计列表</option>
              <option value="period">时间段统计</option>
              <option value="trend">考勤趋势分析</option>
            </select>
          </div>
          <div class="form-group">
            <label>选择课程</label>
            <select v-model="teacherQueryForm.courseId">
              <option value="">请选择课程</option>
              <option v-for="course in courses" :key="course.id" :value="course.id">
                {{ course.course_name }}
              </option>
            </select>
          </div>
          <div class="form-group" v-if="teacherQueryForm.type === 'period'">
            <label>时间段</label>
            <div class="date-range">
              <input type="date" v-model="teacherQueryForm.startDate" />
              <span>至</span>
              <input type="date" v-model="teacherQueryForm.endDate" />
            </div>
          </div>
          <div class="form-group" v-if="teacherQueryForm.type === 'trend'">
            <label>统计天数</label>
            <input type="number" v-model="teacherQueryForm.trendDays" min="1" max="30" value="7" />
          </div>
          <button type="submit" class="btn btn-primary">查询</button>
        </form>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>统计结果</h2>
      </div>
      <div class="card-body">
        <div v-if="loading" class="loading-text">加载中...</div>
        <div v-else-if="!statsData" class="empty-text">请选择条件进行查询</div>
        <div v-else>
          <div class="stats-grid">
            <div class="stats-item stats-item-primary">
              <h3>总课时</h3>
              <p class="stats-number">{{ statsData.total_classes || statsData.total_records || 0 }}</p>
            </div>
            <div class="stats-item stats-item-success">
              <h3>出勤次数</h3>
              <p class="stats-number">{{ statsData.present_count || 0 }}</p>
            </div>
            <div class="stats-item stats-item-danger">
              <h3>缺勤次数</h3>
              <p class="stats-number">{{ statsData.absent_count || 0 }}</p>
            </div>
            <div class="stats-item stats-item-warning">
              <h3>迟到次数</h3>
              <p class="stats-number">{{ statsData.late_count || 0 }}</p>
            </div>
            <div class="stats-item stats-item-info">
              <h3>请假次数</h3>
              <p class="stats-number">{{ statsData.excused_count || 0 }}</p>
            </div>
          </div>

          <div class="stats-rate-container" v-if="statsData.attendance_rate !== undefined">
            <div class="stats-rate-card">
              <h3>出勤率</h3>
              <div class="rate-circle rate-circle-success">
                <span>{{ formatAttendanceRate(statsData.attendance_rate) }}%</span>
              </div>
            </div>
          </div>

          <div v-if="statsData.average_attendance_rate !== undefined" class="stats-rate-container">
            <div class="stats-rate-card">
              <h3>平均出勤率</h3>
              <div class="rate-circle rate-circle-success">
                <span>{{ formatAttendanceRate(statsData.average_attendance_rate) }}%</span>
              </div>
            </div>
          </div>

          <div v-if="studentsStats.length > 0" class="students-stats-table">
            <table class="data-table">
              <thead>
                <tr>
                  <th>排名</th>
                  <th>学生ID</th>
                  <th>学生姓名</th>
                  <th>总课时</th>
                  <th>出勤</th>
                  <th>缺勤</th>
                  <th>迟到</th>
                  <th>请假</th>
                  <th>出勤率</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(student, index) in studentsStats" :key="student.student_id">
                  <td>{{ index + 1 }}</td>
                  <td>{{ student.student_id }}</td>
                  <td>{{ student.student_name || '-' }}</td>
                  <td>{{ student.stats?.total_classes || 0 }}</td>
                  <td class="text-success">{{ student.stats?.present_count || 0 }}</td>
                  <td class="text-danger">{{ student.stats?.absent_count || 0 }}</td>
                  <td class="text-warning">{{ student.stats?.late_count || 0 }}</td>
                  <td class="text-info">{{ student.stats?.excused_count || 0 }}</td>
                  <td>
                    <span :class="['rate-badge', getRateClass(student.stats?.attendance_rate || 0)]">
                      {{ formatAttendanceRate(student.stats?.attendance_rate || 0) }}%
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { statsApi, courseApi } from '@/api'

const authStore = useAuthStore()

const courses = ref([])
const loading = ref(false)
const statsData = ref(null)
const studentsStats = ref([])

const studentQueryForm = ref({
  courseId: ''
})

const teacherQueryForm = ref({
  type: 'course',
  courseId: '',
  startDate: '',
  endDate: '',
  trendDays: 7
})

const loadCourses = async () => {
  try {
    if (authStore.isTeacher) {
      courses.value = await courseApi.getTeacherCourses(authStore.user.id)
    } else if (authStore.isStudent) {
      courses.value = await courseApi.getStudentCourses(authStore.user.id)
    } else if (authStore.isAdmin) {
      courses.value = await courseApi.getCourses()
    }
  } catch (error) {
    console.error('加载课程失败:', error)
  }
}

const loadStudentStats = async () => {
  loading.value = true
  try {
    const params = {}
    if (studentQueryForm.value.courseId) {
      params.course_id = studentQueryForm.value.courseId
    }
    statsData.value = await statsApi.getStudentStats(authStore.user.id, studentQueryForm.value.courseId || null)
    studentsStats.value = []
  } catch (error) {
    console.error('加载统计失败:', error)
  } finally {
    loading.value = false
  }
}

const loadTeacherStats = async () => {
  if (!teacherQueryForm.value.courseId && teacherQueryForm.value.type !== 'trend') {
    alert('请选择课程')
    return
  }

  loading.value = true
  try {
    const type = teacherQueryForm.value.type
    const courseId = teacherQueryForm.value.courseId

    if (type === 'course') {
      statsData.value = await statsApi.getCourseStats(courseId)
      studentsStats.value = []
    } else if (type === 'students') {
      statsData.value = null
      studentsStats.value = await statsApi.getCourseStudentsStats(courseId)
    } else if (type === 'period') {
      if (!teacherQueryForm.value.startDate || !teacherQueryForm.value.endDate) {
        alert('请选择时间段')
        loading.value = false
        return
      }
      statsData.value = await statsApi.getPeriodStats(courseId, teacherQueryForm.value.startDate, teacherQueryForm.value.endDate)
      studentsStats.value = []
    } else if (type === 'trend') {
      statsData.value = null
      studentsStats.value = []
      const trendData = await statsApi.getTrendStats(teacherQueryForm.value.trendDays, courseId || null)
      statsData.value = { trendData }
    }
  } catch (error) {
    console.error('加载统计失败:', error)
  } finally {
    loading.value = false
  }
}

const getRateClass = (rate) => {
  if (rate >= 0.8) return 'rate-high'
  if (rate >= 0.6) return 'rate-medium'
  return 'rate-low'
}

const formatAttendanceRate = (rate) => {
  if (rate === undefined || rate === null) return '0.0'
  if (rate > 1) {
    return rate.toFixed(1)
  }
  return (rate * 100).toFixed(1)
}

onMounted(async () => {
  await loadCourses()
  if (authStore.isStudent) {
    loadStudentStats()
  }
})
</script>

<style scoped>
.stats-page {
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
}

.card-header h2 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.card-body {
  padding: 20px;
}

.query-form {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  align-items: flex-end;
}

.form-group {
  margin-bottom: 0;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
}

.form-group input,
.form-group select {
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
}

.date-range {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.stats-item {
  padding: 20px;
  border-radius: 10px;
  text-align: center;
}

.stats-item h3 {
  margin-bottom: 10px;
  font-size: 14px;
  color: #666;
}

.stats-number {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stats-item-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stats-item-primary h3,
.stats-item-primary .stats-number {
  color: white;
}

.stats-item-success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.stats-item-success h3,
.stats-item-success .stats-number {
  color: white;
}

.stats-item-danger {
  background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
}

.stats-item-danger h3,
.stats-item-danger .stats-number {
  color: white;
}

.stats-item-warning {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stats-item-warning h3,
.stats-item-warning .stats-number {
  color: white;
}

.stats-item-info {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stats-item-info h3,
.stats-item-info .stats-number {
  color: white;
}

.stats-rate-container {
  display: flex;
  justify-content: center;
  margin: 30px 0;
}

.stats-rate-card {
  text-align: center;
}

.rate-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 15px auto;
  font-size: 24px;
  font-weight: bold;
}

.rate-circle-success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
  box-shadow: 0 4px 15px rgba(17, 153, 142, 0.4);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 20px;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: center;
  border-bottom: 1px solid #e9ecef;
}

.data-table th {
  background: #f8f9fa;
  font-weight: 600;
}

.text-success {
  color: #28a745;
}

.text-danger {
  color: #dc3545;
}

.text-warning {
  color: #fd7e14;
}

.text-info {
  color: #17a2b8;
}

.rate-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-weight: 600;
}

.rate-high {
  background: #d4edda;
  color: #155724;
}

.rate-medium {
  background: #fff3cd;
  color: #856404;
}

.rate-low {
  background: #f8d7da;
  color: #721c24;
}

.loading-text,
.empty-text {
  text-align: center;
  padding: 40px;
  color: #666;
}
</style>
