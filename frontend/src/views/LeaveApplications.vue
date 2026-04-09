<template>
  <div class="leave-page">
    <div class="card" v-if="authStore.isStudent">
      <div class="card-header">
        <h2>添加请假申请</h2>
      </div>
      <div class="card-body">
        <form @submit.prevent="addLeaveApplication" class="leave-form">
          <div class="form-group">
            <label>课程</label>
            <select v-model="leaveForm.courseId" required>
              <option value="">请选择课程</option>
              <option v-for="course in courses" :key="course.id" :value="course.id">
                {{ course.course_name }} ({{ course.course_code }})
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>开始日期</label>
            <input type="date" v-model="leaveForm.startDate" required />
          </div>
          <div class="form-group">
            <label>结束日期</label>
            <input type="date" v-model="leaveForm.endDate" required />
          </div>
          <div class="form-group">
            <label>请假原因</label>
            <textarea v-model="leaveForm.reason" rows="3" required></textarea>
          </div>
          <button type="submit" class="btn btn-primary">提交</button>
        </form>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>请假申请列表</h2>
      </div>
      <div class="card-body">
        <table class="data-table">
          <thead>
            <tr>
              <th>申请ID</th>
              <th>学生ID</th>
              <th>学生姓名</th>
              <th>课程</th>
              <th>开始日期</th>
              <th>结束日期</th>
              <th>请假原因</th>
              <th>状态</th>
              <th v-if="authStore.isTeacher || authStore.isAdmin">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="leave in leaveApplications" :key="leave.id">
              <td>{{ leave.id }}</td>
              <td>{{ leave.student_id }}</td>
              <td>{{ leave.student_id }}</td>
              <td>{{ leave.course_id }}</td>
              <td>{{ leave.start_date }}</td>
              <td>{{ leave.end_date }}</td>
              <td>{{ leave.reason }}</td>
              <td>{{ getStatusText(leave.status) }}</td>
              <td v-if="authStore.isTeacher || authStore.isAdmin">
                <button v-if="leave.status === 'pending'" @click="openApproveModal(leave)" class="btn btn-sm btn-primary">审批</button>
              </td>
            </tr>
            <tr v-if="leaveApplications.length === 0">
              <td :colspan="authStore.isTeacher || authStore.isAdmin ? 9 : 8" class="empty-cell">暂无请假申请</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="modal" v-if="showApproveModal" @click.self="closeApproveModal">
      <div class="modal-content">
        <h3>审批请假申请</h3>
        <form @submit.prevent="approveLeave">
          <div class="form-group">
            <label>审批状态</label>
            <select v-model="approveForm.status" required>
              <option value="approved">批准</option>
              <option value="rejected">拒绝</option>
            </select>
          </div>
          <div class="form-actions">
            <button type="button" @click="closeApproveModal" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { leaveApi, courseApi } from '@/api'
import { getStatusText as getStatusTextUtil } from '@/utils'

const authStore = useAuthStore()

const courses = ref([])
const leaveApplications = ref([])
const showApproveModal = ref(false)
const currentLeaveId = ref('')

const leaveForm = ref({
  courseId: '',
  startDate: '',
  endDate: '',
  reason: ''
})

const approveForm = ref({
  status: 'approved'
})

const getStatusText = (status) => getStatusTextUtil(status, 'leave')

const loadCourses = async () => {
  if (!authStore.isStudent) return
  try {
    courses.value = await courseApi.getStudentCourses(authStore.user.id)
  } catch (error) {
    console.error('加载课程失败:', error)
  }
}

const loadLeaveApplications = async () => {
  try {
    const user = authStore.user
    if (authStore.isStudent) {
      leaveApplications.value = await leaveApi.getStudentLeaveApplications(user.id)
    } else if (authStore.isTeacher) {
      leaveApplications.value = await leaveApi.getTeacherLeaveApplications(user.id)
    } else if (authStore.isAdmin) {
      leaveApplications.value = await leaveApi.getAllLeaveApplications()
    }
  } catch (error) {
    console.error('加载请假申请失败:', error)
  }
}

const addLeaveApplication = async () => {
  try {
    await leaveApi.createLeaveApplication({
      student_id: authStore.user.id,
      course_id: parseInt(leaveForm.value.courseId),
      start_date: leaveForm.value.startDate,
      end_date: leaveForm.value.endDate,
      reason: leaveForm.value.reason
    })
    leaveForm.value = {
      courseId: '',
      startDate: '',
      endDate: '',
      reason: ''
    }
    loadLeaveApplications()
  } catch (error) {
    console.error('添加请假申请失败:', error)
    alert('添加失败')
  }
}

const openApproveModal = (leave) => {
  currentLeaveId.value = leave.id
  showApproveModal.value = true
}

const closeApproveModal = () => {
  showApproveModal.value = false
}

const approveLeave = async () => {
  try {
    await leaveApi.approveLeaveApplication(currentLeaveId.value, approveForm.value.status)
    closeApproveModal()
    loadLeaveApplications()
    alert('审批成功')
  } catch (error) {
    console.error('审批请假申请失败:', error)
    alert('审批失败: ' + (error.response?.data?.detail || error.message))
  }
}

onMounted(async () => {
  await loadCourses()
  loadLeaveApplications()
})
</script>

<style scoped>
.leave-page {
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

.leave-form {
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
.form-group select,
.form-group textarea {
  padding: 10px 12px;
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
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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
  max-width: 400px;
}

.modal-content h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #333;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
}

.form-group select {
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
</style>
