import request from './request'

export const attendanceApi = {
  getCourseAttendances(courseId, attendanceDate) {
    return request.get(`/api/attendances/course/${courseId}?attendance_date=${attendanceDate}`)
  },
  getStudentAttendances(studentId, params = {}) {
    const query = new URLSearchParams(params).toString()
    return request.get(`/api/attendances/student/${studentId}${query ? '?' + query : ''}`)
  },
  updateAttendance(attendanceId, status) {
    return request.put(`/api/attendances/${attendanceId}`, { status })
  },
  createCheckinActivity(data) {
    return request.post('/api/attendances/checkin-activity', data)
  },
  getCheckinActivities(courseId) {
    return request.get(`/api/attendances/checkin-activities/${courseId}`)
  },
  endCheckinActivity(activityId) {
    return request.post(`/api/attendances/checkin-activity/${activityId}/end`)
  },
  getCheckinStatus(courseId, activityId) {
    return request.get(`/api/attendances/checkin/status/${courseId}?activity_id=${activityId}`)
  },
  studentCheckin(courseId) {
    return request.post(`/api/attendances/checkin/${courseId}`, {})
  },
  getTodayAttendance(courseId) {
    return request.get(`/api/attendances/today/${courseId}`)
  },
  createCheckinRequest(data) {
    return request.post('/api/attendances/checkin-request', data)
  },
  getStudentCheckinRequests() {
    return request.get('/api/attendances/checkin-requests/student')
  },
  getCourseCheckinRequests(courseId) {
    return request.get(`/api/attendances/checkin-requests/course/${courseId}`)
  },
  getAllCheckinRequests() {
    return request.get('/api/attendances/checkin-requests/all')
  },
  approveCheckinRequest(requestId, status) {
    return request.put(`/api/attendances/checkin-request/${requestId}`, { status })
  }
}
