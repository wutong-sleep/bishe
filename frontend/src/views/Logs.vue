<template>
  <div class="logs-page">
    <div class="card">
      <div class="card-header">
        <h2>操作日志列表</h2>
        <button @click="clearLogs" class="btn btn-secondary">清空日志</button>
      </div>
      <div class="card-body">
        <table class="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>用户</th>
              <th>操作</th>
              <th>IP地址</th>
              <th>操作时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id">
              <td>{{ log.id }}</td>
              <td>{{ log.user_id }}</td>
              <td>{{ log.action }}</td>
              <td>{{ log.ip_address }}</td>
              <td>{{ formatDate(log.created_at) }}</td>
            </tr>
            <tr v-if="logs.length === 0">
              <td colspan="5" class="empty-cell">暂无操作日志</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { systemApi } from '@/api'
import { formatDate } from '@/utils'

const logs = ref([])

const loadLogs = async () => {
  try {
    logs.value = await systemApi.getLogs()
  } catch (error) {
    console.error('加载日志失败:', error)
  }
}

const clearLogs = async () => {
  if (!confirm('确定要清空所有操作日志吗？')) return
  try {
    await systemApi.clearLogs()
    loadLogs()
  } catch (error) {
    console.error('清空日志失败:', error)
  }
}

onMounted(() => {
  loadLogs()
})
</script>

<style scoped>
.logs-page {
  max-width: 1200px;
}

.card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.card-header {
  padding: 20px;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.card-body {
  padding: 20px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #e9ecef;
}

.data-table th {
  background: #f8f9fa;
  font-weight: 600;
}

.empty-cell {
  text-align: center;
  padding: 20px;
  color: #999;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}
</style>
