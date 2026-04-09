<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      <h2>🎓 考勤系统</h2>
    </div>
    <nav class="sidebar-nav">
      <ul class="sidebar-menu">
        <li v-for="item in menuItems" :key="item.path">
          <router-link :to="item.path" class="sidebar-link">
            <span class="sidebar-icon">{{ item.icon }}</span>
            <span class="sidebar-text">{{ item.name }}</span>
          </router-link>
        </li>
      </ul>
    </nav>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const menuItems = computed(() => {
  const role = authStore.user?.role
  const menus = []

  menus.push({ path: '/index', name: '首页', icon: '🏠' })
  menus.push({ path: '/profile', name: '个人中心', icon: '👤' })

  if (role === 'admin') {
    menus.push(
      { path: '/teachers', name: '教师管理', icon: '👨‍🏫' },
      { path: '/classes', name: '班级管理', icon: '🏫' },
      { path: '/courses', name: '课程管理', icon: '📚' },
      { path: '/attendance', name: '考勤管理', icon: '📋' },
      { path: '/leave-applications', name: '请假管理', icon: '📝' },
      { path: '/stats', name: '统计分析', icon: '📊' },
      { path: '/users', name: '用户管理', icon: '👥' },
      { path: '/logs', name: '操作日志', icon: '📜' },
      { path: '/settings', name: '系统设置', icon: '⚙️' }
    )
  } else if (role === 'teacher') {
    menus.push(
      { path: '/courses', name: '我的课程', icon: '📚' },
      { path: '/attendance', name: '考勤录入', icon: '📋' },
      { path: '/leave-applications', name: '请假审批', icon: '📝' },
      { path: '/stats', name: '统计分析', icon: '📊' }
    )
  } else if (role === 'student') {
    menus.push(
      { path: '/courses', name: '我的课程', icon: '📚' },
      { path: '/attendance', name: '签到管理', icon: '✅' },
      { path: '/leave-applications', name: '请假申请', icon: '📝' },
      { path: '/stats', name: '我的统计', icon: '📊' }
    )
  }

  return menus
})
</script>

<style scoped>
.sidebar {
  position: fixed;
  left: 0;
  top: 0;
  width: 250px;
  height: 100vh;
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
  color: white;
  overflow-y: auto;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.sidebar-header h2 {
  margin: 0;
  font-size: 20px;
}

.sidebar-nav {
  padding: 10px 0;
}

.sidebar-menu {
  list-style: none;
  padding: 0;
  margin: 0;
}

.sidebar-link {
  display: flex;
  align-items: center;
  padding: 15px 20px;
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  transition: all 0.3s;
}

.sidebar-link:hover,
.sidebar-link.router-link-active {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

.sidebar-icon {
  margin-right: 12px;
  font-size: 18px;
}

.sidebar-text {
  font-size: 15px;
}
</style>
