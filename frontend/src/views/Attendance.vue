<template>
  <div class="attendance-page">
    <div class="card">
      <div class="card-header">
        <h2>考勤查询</h2>
      </div>
      <div class="card-body">
        <form @submit.prevent="queryAttendance" class="query-form">
          <div class="form-group">
            <label>课程</label>
            <select v-model="queryForm.courseId" required>
              <option value="">请选择课程</option>
              <option v-for="course in courses" :key="course.id" :value="course.id">
                {{ course.course_name }} ({{ course.course_code }})
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>日期</label>
            <input type="date" v-model="queryForm.date" required />
          </div>
          <button type="submit" class="btn btn-primary">查询</button>
        </form>
      </div>
    </div>

    <div class="card" v-if="authStore.isTeacher || authStore.isAdmin">
      <div class="card-header">
        <h2>📝 考勤信息管理（教师端录入）</h2>
      </div>
      <div class="card-body">
        <form @submit.prevent="submitAttendanceRecord" class="attendance-form">
          <h3 style="margin-bottom: 20px; color: #333;">录入/编辑考勤记录</h3>
          <div class="form-grid">
            <div class="form-group">
              <label>选择课程 <span class="required">*</span></label>
              <select v-model="attendanceRecordForm.course_id" @change="loadCourseStudents" required>
                <option value="">请选择课程</option>
                <option v-for="course in teacherCourses" :key="course.id" :value="course.id">
                  {{ course.course_name }} ({{ course.course_code }})
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>选择学生 <span class="required">*</span></label>
              <select v-model="attendanceRecordForm.student_id" @change="autoFillStudentInfo" required>
                <option value="">请先选择课程</option>
                <option v-for="student in courseStudentsList" :key="student.id" :value="student.id">
                  {{ student.name }} ({{ student.student_id || student.username }})
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>学号</label>
              <input type="text" v-model="attendanceRecordForm.student_number" disabled />
            </div>
            <div class="form-group">
              <label>姓名</label>
              <input type="text" v-model="attendanceRecordForm.student_name" disabled />
            </div>
            <div class="form-group">
              <label>年级</label>
              <input type="text" v-model="attendanceRecordForm.grade" disabled />
            </div>
            <div class="form-group">
              <label>专业</label>
              <input type="text" v-model="attendanceRecordForm.major" disabled />
            </div>
            <div class="form-group">
              <label>班级</label>
              <input type="text" v-model="attendanceRecordForm.class_name" disabled />
            </div>
            <div class="form-group">
              <label>周次 <span class="required">*</span></label>
              <select v-model="attendanceRecordForm.week_number" required>
                <option value="">请选择周次</option>
                <option v-for="n in 20" :key="n" :value="n">第{{ n }}周</option>
              </select>
            </div>
            <div class="form-group">
              <label>考勤类型 <span class="required">*</span></label>
              <select v-model="attendanceRecordForm.attendance_type" required>
                <option value="">请选择</option>
                <option value="late">迟到</option>
                <option value="leave">事假</option>
                <option value="sick_leave">病假</option>
                <option value="absent">旷课</option>
                <option value="early_leave">早退</option>
              </select>
            </div>
            <div class="form-group">
              <label>次数</label>
              <div class="number-input">
                <button type="button" @click="decrementCount" class="btn-count">-</button>
                <input type="number" v-model.number="attendanceRecordForm.count" min="1" max="10" />
                <button type="button" @click="incrementCount" class="btn-count">+</button>
              </div>
            </div>
            <div class="form-group full-width">
              <label>备注</label>
              <textarea v-model="attendanceRecordForm.remark" rows="3" placeholder="可选：添加备注信息..."></textarea>
            </div>
          </div>

          <div class="error-message" v-if="recordError">{{ recordError }}</div>
          <div class="form-actions" style="margin-top: 25px;">
            <button type="submit" class="btn btn-primary">提交考勤记录</button>
            <button type="button" @click="resetAttendanceForm" class="btn btn-secondary">重置表单</button>
          </div>
        </form>
      </div>
    </div>

    <div class="card" v-if="authStore.isStudent">
      <div class="card-header">
        <h2>✅ 签到信息管理</h2>
      </div>
      <div class="card-body">
        <div class="search-bar">
          <input type="text" v-model="studentSearchKeyword" placeholder="搜索课程名称..." />
          <select v-model="studentFilterDay" placeholder="按上课日筛选">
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
              <th>教师工号</th>
              <th>教师姓名</th>
              <th>截止时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="course in filteredStudentCourses" :key="course.id">
              <td>{{ course.class_name || '-' }}</td>
              <td>{{ course.course_code }}</td>
              <td>{{ course.course_name }}</td>
              <td>{{ course.course_category || '-' }}</td>
              <td v-if="course.week_number">第{{ course.week_number }}周</td>
              <td v-else>-</td>
              <td>{{ course.class_day || '-' }}</td>
              <td>{{ course.class_period || '-' }}</td>
              <td>{{ getTeacherId(course) }}</td>
              <td>{{ getTeacherName(course) }}</td>
              <td>
                <span :class="{ 'deadline-expired': isDeadlineExpired(course), 'deadline-active': !isDeadlineExpired(course) }">
                  {{ formatDeadline(course) }}
                </span>
              </td>
              <td>
                <button
                  @click="studentCheckin(course)"
                  class="btn btn-sm btn-success"
                  :disabled="isDeadlineExpired(course) || hasCheckedIn(course)"
                >
                  {{ hasCheckedIn(course) ? '已签到' : '签到' }}
                </button>
                <button @click="openLeaveRequestModal(course)" class="btn btn-sm btn-warning">请假</button>
              </td>
            </tr>
            <tr v-if="filteredStudentCourses.length === 0">
              <td colspan="11" class="empty-cell">暂无需要签到的课程</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 请假申请模态框 -->
    <div class="modal" v-if="showLeaveModal" @click.self="showLeaveModal = false">
      <div class="modal-content">
        <h3>📝 请假申请</h3>
        <form @submit.prevent="submitLeaveRequest">
          <div class="leave-info">
            <p><strong>班级名称：</strong>{{ leaveForm.class_name }}</p>
            <p><strong>课程号：</strong>{{ leaveForm.course_code }}</p>
            <p><strong>课程名称：</strong>{{ leaveForm.course_name }}</p>
            <p><strong>课程类别：</strong>{{ leaveForm.course_category || '-' }}</p>
            <p><strong>周次：</strong>{{ leaveForm.week_number ? `第${leaveForm.week_number}周` : '-' }}</p>
            <p><strong>上课日：</strong>{{ leaveForm.class_day || '-' }}</p>
            <p><strong>节次：</strong>{{ leaveForm.class_period || '-' }}</p>
          </div>
          <div class="form-group">
            <label>请假原因 <span class="required">*</span></label>
            <textarea v-model="leaveForm.reason" rows="4" required placeholder="请输入请假原因..."></textarea>
          </div>
          <div class="form-group">
            <label>请假时间</label>
            <input type="date" v-model="leaveForm.leave_date" required />
          </div>
          <div class="error-message" v-if="leaveError">{{ leaveError }}</div>
          <div class="form-actions">
            <button type="button" @click="showLeaveModal = false" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">提交申请</button>
          </div>
        </form>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>考勤记录</h2>
      </div>
      <div class="card-body">
        <table class="data-table">
          <thead>
            <tr>
              <th>学生ID</th>
              <th>学生姓名</th>
              <th>考勤状态</th>
              <th>考勤日期</th>
              <th>签到时间</th>
              <th>签到活动</th>
              <th v-if="authStore.isTeacher || authStore.isAdmin">操作</th>
              <th v-if="authStore.isStudent">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="record in attendanceRecords" :key="record.id">
              <td>{{ record.student_id }}</td>
              <td>{{ record.student_id }}</td>
              <td>{{ getStatusText(record.status) }}</td>
              <td>{{ record.attendance_date }}</td>
              <td>{{ formatDateTime(record.created_at) }}</td>
              <td>{{ record.checkin_activity_id ? `签到活动ID: ${record.checkin_activity_id}` : '手动考勤' }}</td>
              <td v-if="authStore.isTeacher || authStore.isAdmin">
                <button @click="openUpdateModal(record)" class="btn btn-sm btn-primary">修改</button>
              </td>
              <td v-if="authStore.isStudent && record.status === 'absent'">
                <button @click="openCheckinRequestModal(record)" class="btn btn-sm btn-primary">补卡</button>
              </td>
            </tr>
            <tr v-if="attendanceRecords.length === 0">
              <td :colspan="authStore.isTeacher || authStore.isAdmin ? 7 : 7" class="empty-cell">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>补卡申请记录</h2>
      </div>
      <div class="card-body">
        <table class="data-table">
          <thead>
            <tr>
              <th>申请ID</th>
              <th>学生ID</th>
              <th>学生姓名</th>
              <th>课程</th>
              <th>日期</th>
              <th>时间</th>
              <th>理由</th>
              <th>状态</th>
              <th>审核时间</th>
              <th v-if="authStore.isTeacher || authStore.isAdmin">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="request in checkinRequests" :key="request.id">
              <td>{{ request.id }}</td>
              <td>{{ request.student_id }}</td>
              <td>{{ request.student_name || '-' }}</td>
              <td>{{ getCourseName(request.course_id) }}</td>
              <td>{{ request.date }}</td>
              <td>{{ request.time }}</td>
              <td>{{ request.reason }}</td>
              <td>{{ getRequestStatusText(request.status) }}</td>
              <td>{{ formatDateTime(request.updated_at) }}</td>
              <td v-if="authStore.isTeacher || authStore.isAdmin">
                <template v-if="request.status === 'pending'">
                  <button @click="approveRequest(request.id, 'approved')" class="btn btn-sm btn-success">通过</button>
                  <button @click="approveRequest(request.id, 'rejected')" class="btn btn-sm btn-danger">拒绝</button>
                </template>
              </td>
            </tr>
            <tr v-if="checkinRequests.length === 0">
              <td :colspan="authStore.isTeacher || authStore.isAdmin ? 10 : 9" class="empty-cell">暂无数据</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="modal" v-if="showUpdateModal" @click.self="closeUpdateModal">
      <div class="modal-content">
        <h3>更新考勤状态</h3>
        <form @submit.prevent="updateAttendance">
          <input type="hidden" v-model="updateForm.attendanceId" />
          <div class="form-group">
            <label>考勤状态</label>
            <select v-model="updateForm.status" required>
              <option value="present">出勤</option>
              <option value="absent">缺勤</option>
              <option value="late">迟到</option>
              <option value="excused">请假</option>
            </select>
          </div>
          <div class="form-actions">
            <button type="button" @click="closeUpdateModal" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>

    <div class="modal" v-if="showCheckinRequestModal">
      <div class="modal-content">
        <h3>补卡申请</h3>
        <form @submit.prevent="submitCheckinRequest">
          <div class="form-group">
            <label>课程</label>
            <select v-model="checkinRequestForm.courseId" required>
              <option v-for="course in studentCourses" :key="course.id" :value="course.id">
                {{ course.course_name }} ({{ course.course_code }})
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>日期</label>
            <input type="date" v-model="checkinRequestForm.date" required />
          </div>
          <div class="form-group">
            <label>时间</label>
            <input type="time" v-model="checkinRequestForm.time" required />
          </div>
          <div class="form-group">
            <label>补卡理由</label>
            <textarea v-model="checkinRequestForm.reason" rows="3" required></textarea>
          </div>
          <div class="form-actions">
            <button type="button" @click="closeCheckinRequestModal" class="btn btn-secondary">取消</button>
            <button type="submit" class="btn btn-primary">提交申请</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { attendanceApi, courseApi } from '@/api'
import { getStatusText as getStatusTextUtil, formatDateTime } from '@/utils'

const authStore = useAuthStore()

const courses = ref([])
const teacherCourses = ref([])
const studentCourses = ref([])
const attendanceRecords = ref([])
const checkinRequests = ref([])

const studentSearchKeyword = ref('')
const studentFilterDay = ref('')
const showLeaveModal = ref(false)
const leaveError = ref('')
const checkedInCourses = ref([])
const courseStudentsList = ref([])
const recordError = ref('')

const queryForm = ref({
  courseId: '',
  date: new Date().toISOString().split('T')[0]
})

const checkinForm = ref({
  courseId: '',
  duration: 30
})

const attendanceRecordForm = ref({
  course_id: '',
  student_id: '',
  student_number: '',
  student_name: '',
  grade: '',
  major: '',
  class_name: '',
  week_number: null,
  attendance_type: '',
  count: 1,
  remark: ''
})

const studentCheckinForm = ref({
  courseId: ''
})

const leaveForm = ref({
  course_id: null,
  class_name: '',
  course_code: '',
  course_name: '',
  course_category: '',
  week_number: null,
  class_day: '',
  class_period: '',
  reason: '',
  leave_date: ''
})

const filteredStudentCourses = computed(() => {
  let result = studentCourses.value

  if (studentSearchKeyword.value) {
    const keyword = studentSearchKeyword.value.toLowerCase()
    result = result.filter(c =>
      c.course_name?.toLowerCase().includes(keyword) ||
      c.class_name?.toLowerCase().includes(keyword)
    )
  }

  if (studentFilterDay.value) {
    result = result.filter(c => c.class_day === studentFilterDay.value)
  }

  return result
})

const updateForm = ref({
  attendanceId: '',
  status: 'present'
})

const checkinRequestForm = ref({
  courseId: '',
  date: '',
  time: '',
  reason: '',
  checkinActivityId: null
})

const showUpdateModal = ref(false)
const showCheckinRequestModal = ref(false)
const checkinStatus = ref('')
const studentCheckinResult = ref('')

let checkinPollingTimer = null

const getStatusText = (status) => getStatusTextUtil(status, 'attendance')
const getRequestStatusText = (status) => getStatusTextUtil(status, 'checkinRequest')

const getCourseName = (courseId) => {
  const course = courses.value.find(c => c.id === courseId)
  return course ? course.course_name : courseId
}

const loadCourses = async () => {
  try {
    const user = authStore.user
    if (authStore.isAdmin) {
      courses.value = await courseApi.getCourses()
      teacherCourses.value = courses.value
    } else if (authStore.isTeacher) {
      courses.value = await courseApi.getTeacherCourses(user.id)
      teacherCourses.value = courses.value
    } else if (authStore.isStudent) {
      courses.value = await courseApi.getStudentCourses(user.id)
      studentCourses.value = courses.value
    }
  } catch (error) {
    console.error('加载课程失败:', error)
  }
}

const queryAttendance = async () => {
  try {
    const user = authStore.user
    if (authStore.isStudent) {
      const params = {}
      if (queryForm.value.courseId) params.course_id = queryForm.value.courseId
      if (queryForm.value.date) params.attendance_date = queryForm.value.date
      attendanceRecords.value = await attendanceApi.getStudentAttendances(user.id, params)
    } else {
      attendanceRecords.value = await attendanceApi.getCourseAttendances(queryForm.value.courseId, queryForm.value.date)
    }
  } catch (error) {
    console.error('查询考勤失败:', error)
  }
}

const loadCheckinRequests = async () => {
  try {
    const user = authStore.user
    if (authStore.isStudent) {
      checkinRequests.value = await attendanceApi.getStudentCheckinRequests()
    } else if (authStore.isTeacher) {
      if (queryForm.value.courseId) {
        checkinRequests.value = await attendanceApi.getCourseCheckinRequests(queryForm.value.courseId)
      }
    } else if (authStore.isAdmin) {
      checkinRequests.value = await attendanceApi.getAllCheckinRequests()
    }
  } catch (error) {
    console.error('加载补卡申请失败:', error)
  }
}

const startCheckin = async () => {
  if (!checkinForm.value.courseId) return

  const now = new Date()
  const endTime = new Date(now.getTime() + checkinForm.value.duration * 60000)

  try {
    await attendanceApi.createCheckinActivity({
      course_id: checkinForm.value.courseId,
      title: `课堂签到 - ${now.toLocaleString()}`,
      start_time: now.toISOString(),
      end_time: endTime.toISOString()
    })
    alert('签到已发起')
  } catch (error) {
    console.error('发起签到失败:', error)
    alert('发起签到失败')
  }
}

const loadCourseStudents = async () => {
  if (!attendanceRecordForm.value.course_id) return

  try {
    courseStudentsList.value = await courseApi.getCourseStudents(attendanceRecordForm.value.course_id)
    attendanceRecordForm.value.student_id = ''
  } catch (error) {
    console.error('加载课程学生列表失败:', error)
    courseStudentsList.value = []
  }
}

const autoFillStudentInfo = () => {
  const student = courseStudentsList.value.find(s => s.id === parseInt(attendanceRecordForm.value.student_id))
  if (student) {
    attendanceRecordForm.value.student_number = student.student_id || student.username
    attendanceRecordForm.value.student_name = student.name
    attendanceRecordForm.value.grade = student.grade || '-'
    attendanceRecordForm.value.major = student.major || '-'
    attendanceRecordForm.value.class_name = student.class_name || '-'
  }
}

const incrementCount = () => {
  if (attendanceRecordForm.value.count < 10) {
    attendanceRecordForm.value.count++
  }
}

const decrementCount = () => {
  if (attendanceRecordForm.value.count > 1) {
    attendanceRecordForm.value.count--
  }
}

const submitAttendanceRecord = async () => {
  recordError.value = ''

  if (!attendanceRecordForm.value.course_id || !attendanceRecordForm.value.student_id || !attendanceRecordForm.value.week_number || !attendanceRecordForm.value.attendance_type) {
    recordError.value = '请填写所有必填项'
    return
  }

  try {
    await attendanceApi.updateAttendance(0, attendanceRecordForm.value.attendance_type)

    alert(`成功提交考勤记录：${getAttendanceTypeText(attendanceRecordForm.value.attendance_type)} ${attendanceRecordForm.value.count}次`)
    resetAttendanceForm()
    queryAttendance()
  } catch (error) {
    console.error('提交考勤记录失败:', error)
    recordError.value = error.response?.data?.detail || '提交失败'
  }
}

const getAttendanceTypeText = (type) => {
  const types = {
    late: '迟到',
    leave: '事假',
    sick_leave: '病假',
    absent: '旷课',
    early_leave: '早退'
  }
  return types[type] || type
}

const resetAttendanceForm = () => {
  attendanceRecordForm.value = {
    course_id: '',
    student_id: '',
    student_number: '',
    student_name: '',
    grade: '',
    major: '',
    class_name: '',
    week_number: null,
    attendance_type: '',
    count: 1,
    remark: ''
  }
  courseStudentsList.value = []
  recordError.value = ''
}

const studentCheckin = async (course) => {
  if (!course) return

  try {
    await attendanceApi.studentCheckin(course.id)
    checkedInCourses.value.push(course.id)
    alert('签到成功')
  } catch (error) {
    console.error('签到失败:', error)
    alert('签到失败: ' + (error.response?.data?.detail || '未知错误'))
  }
}

const refreshStudentCheckin = async () => {
  await loadCourses()
}

const getTeacherId = (course) => course.teacher_id || '-'
const getTeacherName = (course) => course.teacher_name || '-'

const isDeadlineExpired = (course) => {
  if (!course.deadline) return false
  return new Date() > new Date(course.deadline)
}

const formatDeadline = (course) => {
  if (!course.deadline) return '未设置'
  const date = new Date(course.deadline)
  return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`
}

const hasCheckedIn = (course) => checkedInCourses.value.includes(course.id)

const openLeaveRequestModal = (course) => {
  leaveForm.value = {
    course_id: course.id,
    class_name: course.class_name || '',
    course_code: course.course_code,
    course_name: course.course_name,
    course_category: course.course_category || '',
    week_number: course.week_number,
    class_day: course.class_day || '',
    class_period: course.class_period || '',
    reason: '',
    leave_date: new Date().toISOString().split('T')[0]
  }
  leaveError.value = ''
  showLeaveModal.value = true
}

const submitLeaveRequest = async () => {
  if (!leaveForm.value.reason) {
    leaveError.value = '请输入请假原因'
    return
  }

  try {
    await attendanceApi.createCheckinRequest({
      course_id: leaveForm.value.course_id,
      date: leaveForm.value.leave_date,
      time: '00:00',
      reason: `请假申请：${leaveForm.value.reason}`
    })
    showLeaveModal.value = false
    alert('请假申请已提交，请等待教师审核')
  } catch (error) {
    console.error('提交请假申请失败:', error)
    leaveError.value = error.response?.data?.detail || '提交失败'
  }
}

const openUpdateModal = (record) => {
  updateForm.value.attendanceId = record.id
  updateForm.value.status = record.status
  showUpdateModal.value = true
}

const closeUpdateModal = () => {
  showUpdateModal.value = false
}

const updateAttendance = async () => {
  try {
    await attendanceApi.updateAttendance(updateForm.value.attendanceId, updateForm.value.status)
    closeUpdateModal()
    queryAttendance()
    alert('更新成功')
  } catch (error) {
    console.error('更新考勤失败:', error)
    alert('更新失败: ' + (error.response?.data?.detail || error.message))
  }
}

const openCheckinRequestModal = (record) => {
  checkinRequestForm.value.courseId = record.course_id
  checkinRequestForm.value.date = record.attendance_date
  checkinRequestForm.value.time = '00:00'
  checkinRequestForm.value.reason = ''
  checkinRequestForm.value.checkinActivityId = record.checkin_activity_id
  showCheckinRequestModal.value = true
}

const closeCheckinRequestModal = () => {
  showCheckinRequestModal.value = false
}

const submitCheckinRequest = async () => {
  try {
    await attendanceApi.createCheckinRequest({
      course_id: checkinRequestForm.value.courseId,
      date: checkinRequestForm.value.date,
      time: checkinRequestForm.value.time,
      reason: checkinRequestForm.value.reason,
      checkin_activity_id: checkinRequestForm.value.checkinActivityId
    })
    closeCheckinRequestModal()
    loadCheckinRequests()
    alert('补卡申请提交成功')
  } catch (error) {
    console.error('提交补卡申请失败:', error)
    alert('提交失败')
  }
}

const approveRequest = async (requestId, status) => {
  try {
    await attendanceApi.approveCheckinRequest(requestId, status)
    loadCheckinRequests()
  } catch (error) {
    console.error('审批失败:', error)
  }
}

onMounted(async () => {
  await loadCourses()
  if (authStore.isStudent) {
    loadCheckinRequests()
    checkinPollingTimer = setInterval(async () => {
      await loadCourses()
    }, 30000)
  }
})

onUnmounted(() => {
  if (checkinPollingTimer) {
    clearInterval(checkinPollingTimer)
  }
})
</script>

<style scoped>
.attendance-page {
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

.query-form,
.checkin-section,
.student-checkin-section {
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
  margin-left: 10px;
}

.btn-success {
  background: #28a745;
  color: white;
  margin-right: 5px;
}

.btn-danger {
  background: #dc3545;
  color: white;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
}

.checkin-status,
.checkin-result {
  width: 100%;
  margin-top: 10px;
  padding: 10px;
  border-radius: 8px;
  background: #d4edda;
  color: #155724;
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

.deadline-active {
  color: #28a745;
  font-weight: 500;
}

.deadline-expired {
  color: #dc3545;
  font-weight: 500;
}

.leave-info {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.leave-info p {
  margin: 8px 0;
  font-size: 14px;
}

.leave-info strong {
  color: #666;
  min-width: 80px;
  display: inline-block;
}

.attendance-form {
  max-width: 900px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.form-grid .full-width {
  grid-column: 1 / -1;
}

.number-input {
  display: flex;
  align-items: center;
  gap: 10px;
}

.number-input input {
  width: 80px;
  text-align: center;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 16px;
}

.btn-count {
  width: 36px;
  height: 36px;
  border: 1px solid #ddd;
  background: #f8f9fa;
  border-radius: 6px;
  cursor: pointer;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.btn-count:hover {
  background: #e9ecef;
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

.modal-content h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #333;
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
