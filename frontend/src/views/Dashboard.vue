<template>
  <div class="dashboard">
    <div class="card">
      <div class="card-header">
        <h2>✨ 欢迎使用高校课堂考勤系统</h2>
      </div>
      <div class="card-body">
        <p>本系统为高校教师、学生及管理人员提供一个安全、高效、便捷的考勤管理平台。</p>
        <p>您可以通过左侧菜单访问系统的各项功能。</p>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>⚡ 快捷功能</h2>
      </div>
      <div class="card-body">
        <div class="action-buttons">
          <template v-if="authStore.isAdmin">
            <router-link to="/courses" class="btn btn-primary">课程管理</router-link>
            <router-link to="/users" class="btn btn-primary">用户管理</router-link>
            <router-link to="/leave-applications" class="btn btn-primary">请假管理</router-link>
            <router-link to="/settings" class="btn btn-primary">系统设置</router-link>
            <router-link to="/logs" class="btn btn-primary">操作日志</router-link>
          </template>
          <template v-else-if="authStore.isTeacher">
            <router-link to="/courses" class="btn btn-primary">我的课程</router-link>
            <router-link to="/attendance" class="btn btn-primary">考勤管理</router-link>
            <router-link to="/leave-applications" class="btn btn-primary">请假审批</router-link>
            <router-link to="/stats" class="btn btn-primary">统计分析</router-link>
          </template>
          <template v-else-if="authStore.isStudent">
            <router-link to="/courses" class="btn btn-primary">我的课程</router-link>
            <router-link to="/attendance" class="btn btn-primary">我的考勤</router-link>
            <router-link to="/leave-applications" class="btn btn-primary">请假申请</router-link>
            <router-link to="/stats" class="btn btn-primary">我的统计</router-link>
          </template>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>📢 系统公告</h2>
      </div>
      <div class="card-body">
        <div v-if="loading" class="loading-text">加载中...</div>
        <div v-else-if="notices.length === 0" class="empty-text">暂无公告</div>
        <div v-else class="notice-list">
          <div v-for="notice in notices" :key="notice.id" class="notice-item">
            <h3>{{ notice.title }}</h3>
            <p>{{ notice.content }}</p>
            <p class="notice-time">{{ formatDateTime(notice.created_at) }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { systemApi } from '@/api'
import { formatDateTime } from '@/utils'

const authStore = useAuthStore()
const notices = ref([])
const loading = ref(true)

const loadNotices = async () => {
  try {
    const data = await systemApi.getNotices()
    notices.value = Array.isArray(data) ? data : []
  } catch (error) {
    console.error('加载公告失败:', error)
    notices.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadNotices()
})
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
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

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.btn-primary {
  padding: 10px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  text-decoration: none;
  font-size: 14px;
  display: inline-block;
}

.btn-primary:hover {
  opacity: 0.9;
}

.notice-list {
  max-height: 400px;
  overflow-y: auto;
}

.notice-item {
  padding: 15px;
  border-bottom: 1px solid #e9ecef;
}

.notice-item:last-child {
  border-bottom: none;
}

.notice-item h3 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #333;
}

.notice-item p {
  margin: 0 0 8px 0;
  color: #666;
  line-height: 1.6;
}

.notice-time {
  font-size: 12px;
  color: #999;
  margin: 0;
}

.loading-text,
.empty-text {
  text-align: center;
  padding: 20px;
  color: #666;
}
</style>
