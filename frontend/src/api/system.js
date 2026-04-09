import request from './request'

export const systemApi = {
  getUsers() {
    return request.get('/api/system/users')
  },
  getUserById(userId) {
    return request.get(`/api/system/users/${userId}`)
  },
  createUser(data) {
    return request.post('/api/system/users', data)
  },
  updateUser(userId, data) {
    return request.put(`/api/system/users/${userId}`, data)
  },
  deleteUser(userId) {
    return request.delete(`/api/system/users/${userId}`)
  },
  approveUser(userId) {
    return request.put(`/api/system/users/${userId}/approve`)
  },
  rejectUser(userId) {
    return request.put(`/api/system/users/${userId}/reject`)
  },
  getLogs() {
    return request.get('/api/system/logs')
  },
  clearLogs() {
    return request.delete('/api/system/logs')
  },
  getNotices() {
    return request.get('/api/system/notices')
  },
  createNotice(data) {
    return request.post('/api/system/notices', data)
  },
  updateNotice(id, data) {
    return request.put(`/api/system/notices/${id}`, data)
  },
  deleteNotice(id) {
    return request.delete(`/api/system/notices/${id}`)
  },
  exportData() {
    return request.get('/api/system/backup/export', { responseType: 'blob' })
  },
  importData(data) {
    return request.post('/api/system/backup/import', data)
  }
}
