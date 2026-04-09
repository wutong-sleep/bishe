<template>
  <div class="settings-page">
    <div class="tabs">
      <button :class="['tab-btn', { active: currentTab === 'backup' }]" @click="currentTab = 'backup'">数据备份恢复</button>
      <button :class="['tab-btn', { active: currentTab === 'notices' }]" @click="switchToNotices">系统公告管理</button>
    </div>

    <div v-if="currentTab === 'backup'" class="tab-content">
      <div class="settings-row">
        <div class="settings-card">
          <div class="settings-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <span>📤</span>
          </div>
          <div class="settings-info">
            <h3>数据备份</h3>
            <p>导出系统所有数据为JSON文件，可用于数据备份或迁移。</p>
            <button @click="exportData" class="btn btn-primary">导出数据</button>
          </div>
        </div>

        <div class="settings-card">
          <div class="settings-icon" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
            <span>📥</span>
          </div>
          <div class="settings-info">
            <h3>数据恢复</h3>
            <p>从JSON文件导入数据，已存在的数据将被跳过。</p>
            <input type="file" ref="importFileInput" @change="handleImport" accept=".json" style="display: none" />
            <button @click="$refs.importFileInput.click()" class="btn btn-success">选择文件导入</button>
            <p v-if="importResult" :class="['import-result', importResult.success ? 'success' : 'error']">
              {{ importResult.message }}
            </p>
          </div>
        </div>
      </div>

      <div class="backup-tips">
        <h4>💡 使用提示</h4>
        <ul>
          <li>建议定期备份数据，以防数据丢失</li>
          <li>导入数据时，已存在的记录将被跳过，不会覆盖</li>
          <li>备份文件包含用户、课程、考勤记录等所有数据</li>
        </ul>
      </div>
    </div>

    <div v-if="currentTab === 'notices'" class="tab-content">
      <div class="notice-form-card">
        <h3>发布公告</h3>
        <form @submit.prevent="addNotice">
          <div class="form-group">
            <label>标题</label>
            <input type="text" v-model="noticeForm.title" placeholder="请输入公告标题" required />
          </div>
          <div class="form-group">
            <label>内容</label>
            <textarea v-model="noticeForm.content" rows="4" placeholder="请输入公告内容" required></textarea>
          </div>
          <button type="submit" class="btn btn-primary">发布公告</button>
        </form>
      </div>

      <div class="notice-list-card">
        <h3>公告列表</h3>
        <table class="data-table">
          <thead>
            <tr>
              <th style="width: 60px;">ID</th>
              <th style="width: 150px;">标题</th>
              <th>内容</th>
              <th style="width: 160px;">发布时间</th>
              <th style="width: 140px;">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="notice in notices" :key="notice.id">
              <td>{{ notice.id }}</td>
              <td><strong>{{ notice.title }}</strong></td>
              <td class="content-cell">{{ notice.content && notice.content.length > 60 ? notice.content.substring(0, 60) + '...' : notice.content }}</td>
              <td>{{ notice.created_at ? new Date(notice.created_at).toLocaleString() : '-' }}</td>
              <td>
                <button @click="openEditNotice(notice)" class="btn btn-sm btn-outline-primary">编辑</button>
                <button @click="deleteNotice(notice.id)" class="btn btn-sm btn-outline-danger">删除</button>
              </td>
            </tr>
            <tr v-if="notices.length === 0">
              <td colspan="5" class="empty-cell">暂无公告</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="modal" v-if="showEditModal">
      <div class="modal-content">
        <h3>编辑公告</h3>
        <form @submit.prevent="updateNotice">
          <input type="hidden" v-model="editNoticeForm.id" />
          <div class="form-group">
            <label>标题</label>
            <input type="text" v-model="editNoticeForm.title" required />
          </div>
          <div class="form-group">
            <label>内容</label>
            <textarea v-model="editNoticeForm.content" rows="4" required></textarea>
          </div>
          <div class="form-actions">
            <button type="submit" class="btn btn-primary">保存</button>
            <button type="button" @click="showEditModal = false" class="btn btn-secondary">取消</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { systemApi } from '@/api'

const currentTab = ref('backup')
const notices = ref([])
const showEditModal = ref(false)
const importResult = ref(null)

const noticeForm = ref({
  title: '',
  content: ''
})

const editNoticeForm = ref({
  id: '',
  title: '',
  content: ''
})

const switchToNotices = () => {
  currentTab.value = 'notices'
  loadNotices()
}

const loadNotices = async () => {
  try {
    notices.value = await systemApi.getNotices()
  } catch (error) {
    console.error('加载公告失败:', error)
  }
}

const addNotice = async () => {
  try {
    await systemApi.createNotice(noticeForm.value)
    noticeForm.value = { title: '', content: '' }
    loadNotices()
    alert('公告发布成功')
  } catch (error) {
    console.error('发布公告失败:', error)
  }
}

const openEditNotice = (notice) => {
  editNoticeForm.value = {
    id: notice.id,
    title: notice.title,
    content: notice.content
  }
  showEditModal.value = true
}

const updateNotice = async () => {
  try {
    await systemApi.updateNotice(editNoticeForm.value.id, {
      title: editNoticeForm.value.title,
      content: editNoticeForm.value.content
    })
    showEditModal.value = false
    loadNotices()
  } catch (error) {
    console.error('更新公告失败:', error)
  }
}

const deleteNotice = async (id) => {
  if (!confirm('确定要删除这条公告吗？')) return
  try {
    await systemApi.deleteNotice(id)
    loadNotices()
  } catch (error) {
    console.error('删除公告失败:', error)
  }
}

const exportData = async () => {
  try {
    const blob = await systemApi.exportData()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `backup_${new Date().toISOString().slice(0, 10)}.json`
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    a.remove()
    alert('数据导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    alert('导出失败')
  }
}

const handleImport = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  const reader = new FileReader()
  reader.onload = async (e) => {
    try {
      const content = e.target.result
      const result = await systemApi.importData(JSON.parse(content))
      importResult.value = { success: true, message: result.message || '导入成功' }
    } catch (error) {
      importResult.value = { success: false, message: '导入失败' }
    }
  }
  reader.readAsText(file)
  event.target.value = ''
}

onMounted(() => {
})
</script>

<style scoped>
.settings-page {
  max-width: 1200px;
}

.tabs {
  display: flex;
  gap: 5px;
  margin-bottom: 25px;
  border-bottom: 2px solid #e9ecef;
  padding-bottom: 0;
}

.tab-btn {
  padding: 12px 24px;
  border: none;
  background: transparent;
  cursor: pointer;
  font-size: 15px;
  color: #666;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
  transition: all 0.3s;
}

.tab-btn:hover {
  color: #333;
  background: #f8f9fa;
}

.tab-btn.active {
  color: #667eea;
  border-bottom-color: #667eea;
  font-weight: 600;
}

.settings-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 25px;
}

.settings-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

.settings-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  flex-shrink: 0;
}

.settings-info h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
  color: #333;
}

.settings-info p {
  margin: 0 0 15px 0;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.backup-tips {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 20px;
  border-left: 4px solid #667eea;
}

.backup-tips h4 {
  margin: 0 0 12px 0;
  font-size: 15px;
  color: #333;
}

.backup-tips ul {
  margin: 0;
  padding-left: 20px;
  color: #666;
  font-size: 14px;
}

.backup-tips li {
  margin-bottom: 6px;
}

.notice-form-card,
.notice-list-card {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.notice-form-card h3,
.notice-list-card h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #333;
  padding-bottom: 15px;
  border-bottom: 1px solid #e9ecef;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 12px 15px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  box-sizing: border-box;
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

.content-cell {
  max-width: 300px;
  word-break: break-all;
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

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
  border: none;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-sm {
  padding: 6px 12px;
  font-size: 13px;
  margin-right: 5px;
}

.btn-outline-primary {
  background: transparent;
  border: 1px solid #667eea;
  color: #667eea;
}

.btn-outline-primary:hover {
  background: #667eea;
  color: white;
}

.btn-outline-danger {
  background: transparent;
  border: 1px solid #dc3545;
  color: #dc3545;
}

.btn-outline-danger:hover {
  background: #dc3545;
  color: white;
}

.import-result {
  margin-top: 10px;
  font-size: 14px;
}

.import-result.success {
  color: #28a745;
}

.import-result.error {
  color: #dc3545;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 25px;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
}

.modal-content h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #333;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.form-actions .btn {
  flex: 1;
}
</style>
