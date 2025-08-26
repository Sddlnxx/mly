import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

// 设置axios默认配置
axios.defaults.baseURL = API_BASE_URL

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  
  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_admin || false)
  
  // 设置认证头
  const setAuthHeader = (authToken) => {
    if (authToken) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${authToken}`
    } else {
      delete axios.defaults.headers.common['Authorization']
    }
  }
  
  // 初始化时设置认证头
  if (token.value) {
    setAuthHeader(token.value)
  }
  
  // 登录
  const login = async (username, password) => {
    try {
      const formData = new FormData()
      formData.append('username', username)
      formData.append('password', password)
      
      const response = await axios.post('/token', formData)
      const { access_token } = response.data
      
      // 保存token
      token.value = access_token
      localStorage.setItem('token', access_token)
      setAuthHeader(access_token)
      
      // 获取用户信息
      await fetchUserInfo()
      
      return response.data
    } catch (error) {
      throw new Error(error.response?.data?.detail || '登录失败')
    }
  }
  
  // 注册
  const register = async (userData) => {
    try {
      const response = await axios.post('/register', userData)
      return response.data
    } catch (error) {
      throw new Error(error.response?.data?.detail || '注册失败')
    }
  }
  
  // 获取用户信息
  const fetchUserInfo = async () => {
    try {
      const response = await axios.get('/users/me')
      user.value = response.data
      localStorage.setItem('user', JSON.stringify(response.data))
      return response.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      logout()
      throw error
    }
  }
  
  // 登出
  const logout = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setAuthHeader(null)
  }
  
  // 检查token有效性
  const checkAuth = async () => {
    if (!token.value) {
      return false
    }
    
    try {
      await fetchUserInfo()
      return true
    } catch (error) {
      logout()
      return false
    }
  }
  
  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    login,
    register,
    logout,
    fetchUserInfo,
    checkAuth
  }
})
