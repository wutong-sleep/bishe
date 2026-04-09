<template>
  <header class="top-nav">
    <h1 class="page-title">{{ pageTitle }}</h1>
    <div class="user-info">
      <span class="user-name">欢迎，{{ authStore.user?.name }} ({{ roleText }})</span>
      <button class="btn btn-logout" @click="handleLogout">登出</button>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getRoleText } from '@/utils'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const pageTitle = computed(() => {
  const titleMap = {
    'Dashboard': '🏠 首页',
    'Attendance': '📋 考勤管理',
    'Courses': '📚 课程管理',
    'Users': '👥 用户管理',
    'LeaveApplications': '📝 请假管理',
    'Stats': '📊 统计分析',
    'Logs': '📜 操作日志',
    'Settings': '⚙️ 系统设置'
  }
  return titleMap[route.name] || '考勤系统'
})

const roleText = computed(() => {
  return getRoleText(authStore.user?.role)
})

const handleLogout = async () => {
  await authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 25px;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.page-title {
  margin: 0;
  font-size: 20px;
  color: #333;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-name {
  color: #666;
  font-size: 14px;
}

.btn-logout {
  padding: 8px 20px;
  background: #dc3545;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.btn-logout:hover {
  background: #c82333;
}
</style>
