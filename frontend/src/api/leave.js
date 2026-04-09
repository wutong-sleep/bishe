import request from './request'

export const leaveApi = {
  getStudentLeaveApplications(studentId) {
    return request.get(`/api/leave-applications/student/${studentId}`)
  },
  getTeacherLeaveApplications(teacherId) {
    return request.get(`/api/leave-applications/teacher/${teacherId}`)
  },
  getAllLeaveApplications() {
    return request.get('/api/leave-applications/all')
  },
  createLeaveApplication(data) {
    return request.post('/api/leave-applications', data)
  },
  approveLeaveApplication(id, status) {
    return request.put(`/api/leave-applications/${id}/approve`, { status })
  }
}
