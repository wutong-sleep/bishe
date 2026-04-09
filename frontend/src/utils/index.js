export function escapeHtml(text) {
  if (!text) return ''
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

export function getStatusText(status, type = 'attendance') {
  if (type === 'attendance') {
    const statusMap = {
      'present': '出勤',
      'absent': '缺勤',
      'late': '迟到',
      'excused': '请假'
    }
    return statusMap[status] || status
  } else if (type === 'leave') {
    const statusMap = {
      'pending': '待审批',
      'approved': '已批准',
      'rejected': '已拒绝'
    }
    return statusMap[status] || status
  } else if (type === 'checkinRequest') {
    const statusMap = {
      'pending': '待审核',
      'approved': '已通过',
      'rejected': '已拒绝'
    }
    return statusMap[status] || status
  } else if (type === 'user') {
    const statusMap = {
      'active': '已激活',
      'pending': '待审核',
      'rejected': '已拒绝'
    }
    return statusMap[status] || status
  }
  return status
}

export function getRoleText(role) {
  const roleMap = {
    'admin': '管理员',
    'teacher': '教师',
    'student': '学生'
  }
  return roleMap[role] || role
}

export function formatDate(dateString) {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
}

export function formatDateTime(dateString) {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleString()
}

export function validateEmail(email) {
  const pattern = /^[1-9]\d{4,}@qq\.com$/
  return pattern.test(email)
}

export function validatePhone(phone) {
  const pattern = /^1[3-9]\d{9}$/
  return pattern.test(phone)
}
