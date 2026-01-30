import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI, userAPI } from '@/api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))
  
  // 是否已登录
  const isLoggedIn = computed(() => !!token.value)
  
  // 用户角色
  const userRole = computed(() => userInfo.value.role || '')
  
  // 用户角色显示名称
  const userRoleDisplay = computed(() => userInfo.value.role_display || '')
  
  // 登录
  const login = async (username, password) => {
    try {
      const res = await authAPI.login({ username, password })
      
      if (!res || !res.access) {
        console.error('登录响应数据异常:', res)
        return false
      }
      
      // 设置 token
      localStorage.setItem('token', res.access)
      localStorage.setItem('refreshToken', res.refresh)
      token.value = res.access
      
      // 获取用户信息
      try {
        await getUserInfo()
        return true
      } catch (userInfoError) {
        console.error('获取用户信息失败:', userInfoError)
        return true
      }
    } catch (error) {
      console.error('登录失败:', error)
      token.value = ''
      localStorage.removeItem('token')
      localStorage.removeItem('refreshToken')
      return false
    }
  }
  
  // 获取用户信息
  const getUserInfo = async () => {
    try {
      const res = await userAPI.getMe()
      userInfo.value = res
      localStorage.setItem('userInfo', JSON.stringify(res))
      return res
    } catch (error) {
      console.error('获取用户信息失败:', error)
      throw error
    }
  }
  
  // 登出
  const logout = () => {
    token.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
    localStorage.removeItem('userInfo')
  }
  
  // 检查权限
  const hasRole = (role) => {
    if (Array.isArray(role)) {
      return role.includes(userRole.value)
    }
    return userRole.value === role
  }
  
  return {
    token,
    userInfo,
    isLoggedIn,
    userRole,
    userRoleDisplay,
    login,
    getUserInfo,
    logout,
    hasRole
  }
})
