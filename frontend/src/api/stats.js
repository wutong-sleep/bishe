import request from './request'

export const statsApi = {
  getStudentStats(studentId, courseId) {
    const url = courseId
      ? `/api/stats/student/${studentId}?course_id=${courseId}`
      : `/api/stats/student/${studentId}`
    return request.get(url)
  },
  getCourseStats(courseId) {
    return request.get(`/api/stats/course/${courseId}`)
  },
  getCourseStudentsStats(courseId) {
    return request.get(`/api/stats/course/${courseId}/students`)
  },
  getPeriodStats(courseId, startDate, endDate) {
    return request.get(`/api/stats/period?course_id=${courseId}&start_date=${startDate}&end_date=${endDate}`)
  },
  getTrendStats(days, courseId) {
    const url = courseId
      ? `/api/stats/trend?days=${days}&course_id=${courseId}`
      : `/api/stats/trend?days=${days}`
    return request.get(url)
  }
}
