import request from './request'

export const authApi = {
  login(data) {
    return request.post('/api/auth/login', data)
  },
  register(data) {
    return request.post('/api/auth/register', data)
  },
  logout() {
    return request.post('/api/auth/logout')
  },
  sendVerificationCode(email) {
    return request.post('/api/auth/send-verification-code', { email })
  },
  verifyCode(email, code) {
    return request.post('/api/auth/verify-code', { email, verification_code: code })
  },
  changePassword(data) {
    return request.put('/api/auth/change-password', data)
  }
}
