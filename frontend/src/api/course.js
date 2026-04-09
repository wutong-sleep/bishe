import request from './request'

export const courseApi = {
  getCourses() {
    return request.get('/api/courses')
  },
  getTeacherCourses(teacherId) {
    return request.get(`/api/courses/teacher/${teacherId}`)
  },
  getStudentCourses(studentId) {
    return request.get(`/api/courses/student/${studentId}`)
  },
  getCourseById(courseId) {
    return request.get(`/api/courses/${courseId}`)
  },
  createCourse(data) {
    return request.post('/api/courses', data)
  },
  updateCourse(courseId, data) {
    return request.put(`/api/courses/${courseId}`, data)
  },
  deleteCourse(courseId) {
    return request.delete(`/api/courses/${courseId}`)
  },
  getCourseStudents(courseId) {
    return request.get(`/api/courses/${courseId}/student-list`)
  },
  addStudentToCourse(courseId, studentId) {
    return request.post(`/api/courses/${courseId}/students`, { student_id: studentId })
  },
  removeStudentFromCourse(courseId, studentId) {
    return request.delete(`/api/courses/${courseId}/students/${studentId}`)
  }
}
