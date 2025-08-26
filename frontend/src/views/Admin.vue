<template>
  <div class="admin-container">
    <div class="admin-header">
      <h1>🛠️ 管理员后台</h1>
      <p>系统管理和监控面板</p>
    </div>
    
    <el-tabs v-model="activeTab" class="admin-tabs">
      <!-- 仪表板 -->
      <el-tab-pane label="📊 仪表板" name="dashboard">
        <div class="dashboard">
          <el-row :gutter="20" class="stats-row">
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon user-icon">
                    <el-icon><User /></el-icon>
                  </div>
                  <div class="stat-info">
                    <h3>{{ dashboardData.users?.total || 0 }}</h3>
                    <p>总用户数</p>
                  </div>
                </div>
              </el-card>
            </el-col>
            
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon active-icon">
                    <el-icon><Check /></el-icon>
                  </div>
                  <div class="stat-info">
                    <h3>{{ dashboardData.users?.active || 0 }}</h3>
                    <p>活跃用户</p>
                  </div>
                </div>
              </el-card>
            </el-col>
            
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon session-icon">
                    <el-icon><ChatDotRound /></el-icon>
                  </div>
                  <div class="stat-info">
                    <h3>{{ dashboardData.sessions?.total || 0 }}</h3>
                    <p>总会话数</p>
                  </div>
                </div>
              </el-card>
            </el-col>
            
            <el-col :span="6">
              <el-card class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon document-icon">
                    <el-icon><Document /></el-icon>
                  </div>
                  <div class="stat-info">
                    <h3>{{ dashboardData.system?.documents || 0 }}</h3>
                    <p>文档数量</p>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>
          
          <el-row :gutter="20" class="charts-row">
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>📈 用户统计</span>
                </template>
                <div class="chart-placeholder">
                  <el-descriptions :column="2" border>
                    <el-descriptions-item label="总用户">
                      {{ dashboardData.users?.total || 0 }}
                    </el-descriptions-item>
                    <el-descriptions-item label="活跃用户">
                      {{ dashboardData.users?.active || 0 }}
                    </el-descriptions-item>
                    <el-descriptions-item label="管理员">
                      {{ dashboardData.users?.admins || 0 }}
                    </el-descriptions-item>
                    <el-descriptions-item label="禁用用户">
                      {{ dashboardData.users?.inactive || 0 }}
                    </el-descriptions-item>
                  </el-descriptions>
                </div>
              </el-card>
            </el-col>
            
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>📋 最近活动</span>
                </template>
                <div class="recent-activity">
                  <el-timeline>
                    <el-timeline-item 
                      v-for="activity in dashboardData.recent_activity" 
                      :key="activity.id"
                      :timestamp="formatTime(activity.created_at)"
                    >
                      {{ activity.action }}: {{ activity.details }}
                    </el-timeline-item>
                  </el-timeline>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>
      
      <!-- 用户管理 -->
      <el-tab-pane label="👥 用户管理" name="users">
        <div class="users-management">
          <div class="table-header">
            <h3>用户列表</h3>
            <el-button @click="loadUsers" :loading="loadingUsers">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          
          <el-table :data="users" stripe style="width: 100%">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="username" label="用户名" width="120" />
            <el-table-column prop="email" label="邮箱" width="200" />
            <el-table-column prop="full_name" label="姓名" width="120" />
            <el-table-column label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                  {{ scope.row.is_active ? '活跃' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="角色" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.is_admin ? 'warning' : 'info'">
                  {{ scope.row.is_admin ? '管理员' : '用户' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="注册时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="last_login" label="最后登录" width="180">
              <template #default="scope">
                {{ scope.row.last_login ? formatTime(scope.row.last_login) : '未登录' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200">
              <template #default="scope">
                <el-button 
                  size="small" 
                  :type="scope.row.is_active ? 'danger' : 'success'"
                  @click="toggleUserActive(scope.row)"
                >
                  {{ scope.row.is_active ? '禁用' : '启用' }}
                </el-button>
                <el-button 
                  size="small" 
                  :type="scope.row.is_admin ? 'warning' : 'primary'"
                  @click="toggleUserAdmin(scope.row)"
                  :disabled="scope.row.id === authStore.user.id"
                >
                  {{ scope.row.is_admin ? '撤销管理员' : '设为管理员' }}
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>
      
      <!-- 系统日志 -->
      <el-tab-pane label="📝 系统日志" name="logs">
        <div class="system-logs">
          <div class="table-header">
            <h3>系统日志</h3>
            <el-button @click="loadLogs" :loading="loadingLogs">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          
          <el-table :data="logs" stripe style="width: 100%">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="action" label="操作" width="120" />
            <el-table-column prop="details" label="详情" />
            <el-table-column prop="user_id" label="用户ID" width="80" />
            <el-table-column prop="ip_address" label="IP地址" width="120" />
            <el-table-column prop="created_at" label="时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>
      
      <!-- 用户会话 -->
      <el-tab-pane label="💬 用户会话" name="sessions">
        <div class="user-sessions">
          <div class="table-header">
            <h3>用户会话记录</h3>
            <el-button @click="loadSessions" :loading="loadingSessions">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
          
          <el-table :data="sessions" stripe style="width: 100%">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="user_id" label="用户ID" width="80" />
            <el-table-column prop="question" label="问题" width="300">
              <template #default="scope">
                <el-tooltip :content="scope.row.question" placement="top">
                  <span>{{ scope.row.question.substring(0, 50) }}...</span>
                </el-tooltip>
              </template>
            </el-table-column>
            <el-table-column prop="answer" label="回答" width="300">
              <template #default="scope">
                <el-tooltip :content="scope.row.answer" placement="top">
                  <span>{{ scope.row.answer.substring(0, 50) }}...</span>
                </el-tooltip>
              </template>
            </el-table-column>
            <el-table-column prop="confidence" label="置信度" width="100" />
            <el-table-column prop="created_at" label="时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  User, Check, ChatDotRound, Document, Refresh
} from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'
import axios from 'axios'

const authStore = useAuthStore()

const activeTab = ref('dashboard')
const dashboardData = ref({})
const users = ref([])
const logs = ref([])
const sessions = ref([])

const loadingUsers = ref(false)
const loadingLogs = ref(false)
const loadingSessions = ref(false)

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  return new Date(timeStr).toLocaleString('zh-CN')
}

// 加载仪表板数据
const loadDashboard = async () => {
  try {
    const response = await axios.get('/admin/dashboard')
    dashboardData.value = response.data
  } catch (error) {
    ElMessage.error('加载仪表板数据失败')
  }
}

// 加载用户列表
const loadUsers = async () => {
  loadingUsers.value = true
  try {
    const response = await axios.get('/users')
    users.value = response.data
  } catch (error) {
    ElMessage.error('加载用户列表失败')
  } finally {
    loadingUsers.value = false
  }
}

// 加载系统日志
const loadLogs = async () => {
  loadingLogs.value = true
  try {
    const response = await axios.get('/admin/logs')
    logs.value = response.data.logs
  } catch (error) {
    ElMessage.error('加载系统日志失败')
  } finally {
    loadingLogs.value = false
  }
}

// 加载用户会话
const loadSessions = async () => {
  loadingSessions.value = true
  try {
    const response = await axios.get('/admin/sessions')
    sessions.value = response.data.sessions
  } catch (error) {
    ElMessage.error('加载用户会话失败')
  } finally {
    loadingSessions.value = false
  }
}

// 切换用户状态
const toggleUserActive = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要${user.is_active ? '禁用' : '启用'}用户 ${user.username} 吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await axios.put(`/users/${user.id}/toggle-active`)
    ElMessage.success(`用户 ${user.username} 已${user.is_active ? '禁用' : '启用'}`)
    loadUsers()
    loadDashboard()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

// 切换管理员权限
const toggleUserAdmin = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要${user.is_admin ? '撤销' : '授予'}用户 ${user.username} 的管理员权限吗？`,
      '确认操作',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await axios.put(`/users/${user.id}/toggle-admin`)
    ElMessage.success(`用户 ${user.username} 的管理员权限已${user.is_admin ? '撤销' : '授予'}`)
    loadUsers()
    loadDashboard()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

onMounted(() => {
  loadDashboard()
  loadUsers()
  loadLogs()
  loadSessions()
})
</script>

<style scoped>
.admin-container {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.admin-header {
  text-align: center;
  margin-bottom: 30px;
}

.admin-header h1 {
  color: #333;
  margin-bottom: 10px;
}

.admin-header p {
  color: #666;
  font-size: 16px;
}

.admin-tabs {
  background: white;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.stat-content {
  display: flex;
  align-items: center;
  padding: 10px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
  font-size: 24px;
  color: white;
}

.user-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.active-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.session-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.document-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info h3 {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin: 0;
}

.stat-info p {
  color: #666;
  margin: 5px 0 0 0;
  font-size: 14px;
}

.charts-row {
  margin-top: 20px;
}

.chart-placeholder {
  min-height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.recent-activity {
  max-height: 300px;
  overflow-y: auto;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.table-header h3 {
  color: #333;
  margin: 0;
}

:deep(.el-tab-pane) {
  padding: 20px 0;
}

:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-card) {
  border-radius: 10px;
}
</style>
