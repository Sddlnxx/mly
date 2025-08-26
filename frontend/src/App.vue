<template>
  <div id="app">
    <!-- 未登录状态 -->
    <div v-if="!authStore.isAuthenticated" class="auth-layout">
      <router-view />
    </div>
    
    <!-- 已登录状态 - 移除蓝色导航栏，使用组件内的白色导航栏 -->
    <div v-else style="height: 100vh;">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { 
  Document as DocumentIcon, 
  ChatDotSquare as ChatIcon, 
  FolderOpened as FolderIcon, 
  Upload as UploadIcon, 
  DataAnalysis as AnalysisIcon,
  Setting as SettingIcon,
  User as UserIcon,
  ArrowDown as ArrowDownIcon,
  Message as MessageIcon,
  Star as StarIcon,
  SwitchButton as SwitchButtonIcon
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from './stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '确认退出', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    
    authStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch (error) {
    // 用户取消
  }
}
</script>

<style>
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
}

 .header {
   background: linear-gradient(135deg, #1890ff 0%, #40a9ff 100%);
   color: white;
   padding: 0;
   box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
 }

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.nav-section {
  display: flex;
  align-items: center;
  gap: 20px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: 600;
}

.nav-menu {
  background: transparent !important;
  border-bottom: none !important;
}

.nav-menu .el-menu-item {
  color: rgba(255, 255, 255, 0.8) !important;
  border-bottom: 2px solid transparent !important;
}

.nav-menu .el-menu-item:hover,
.nav-menu .el-menu-item.is-active {
  color: white !important;
  border-bottom-color: white !important;
  background: rgba(255, 255, 255, 0.1) !important;
}

.main-content {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}

.auth-layout {
  min-height: 100vh;
}

.user-dropdown {
  margin-left: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(255, 255, 255, 0.9);
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.user-info:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}
</style> 