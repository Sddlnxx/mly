import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import Major from '../views/Major.vue'
import ThreeDModel from '../views/ThreeDModel.vue'
import Medical from '../views/Medical.vue'
import Health from '../views/Health.vue'
import Documents from '../views/Documents.vue'
import Upload from '../views/Upload.vue'
import Stats from '../views/Stats.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Admin from '../views/Admin.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresGuest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresGuest: true }
  },
  {
    path: '/',
    name: 'Major',
    component: Major,
    meta: { requiresAuth: true }
  },
  {
    path: '/major',
    name: 'MajorChat',
    component: Major,
    meta: { requiresAuth: true }
  },
  {
    path: '/3dmodel',
    name: 'ThreeDModel',
    component: ThreeDModel,
    meta: { requiresAuth: true }
  },
  {
    path: '/health',
    name: 'Health',
    component: Health,
    meta: { requiresAuth: true }
  },
  {
    path: '/medical',
    name: 'Medical',
    component: Medical,
    meta: { requiresAuth: true }
  },
  {
    path: '/documents',
    name: 'Documents',
    component: Documents,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/upload',
    name: 'Upload',
    component: Upload,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/stats',
    name: 'Stats',
    component: Stats,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: Admin,
    meta: { requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  
  // 检查认证状态
  if (authStore.token && !authStore.user) {
    try {
      await authStore.checkAuth()
    } catch (error) {
      console.error('认证检查失败:', error)
    }
  }
  
  // 需要登录的路由
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  
  // 需要管理员权限的路由
  if (to.meta.requiresAdmin && !authStore.isAdmin) {
    next({ name: 'Major' })
    return
  }
  
  // 已登录用户访问登录/注册页面
  if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next({ name: 'Major' })
    return
  }
  
  next()
})

export default router 