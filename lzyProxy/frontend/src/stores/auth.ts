import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User } from '@/types'
import * as authApi from '@/api/auth'
import { createDiscreteApi } from 'naive-ui'

const { message } = createDiscreteApi(['message'])

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isAuthenticated = computed(() => !!user.value || !!token.value)

  // 初始化时尝试获取用户信息
  const init = async () => {
    if (token.value) {
      try {
        const userData = await authApi.getCurrentUser()
        user.value = userData
      } catch (error) {
        console.error('Failed to fetch user info:', error)
        logout()
      }
    }
  }

  // 登录
  const login = async (username: string, password: string) => {
    try {
      const data = await authApi.login({ username, password })

      // 保存 JWT token
      if (data.token) {
        token.value = data.token
        localStorage.setItem('token', data.token)
      }
      if (data.refresh) {
        localStorage.setItem('refresh_token', data.refresh)
      }

      // 保存用户信息
      if (data.user) {
        user.value = data.user
      }

      message.success('登录成功')
      return true
    } catch (error: any) {
      message.error(error.message || '登录失败')
      return false
    }
  }

  // 注册
  const register = async (username: string, email: string, password: string) => {
    try {
      const data = await authApi.register({ username, email, password })

      // 保存 JWT token
      if (data.token) {
        token.value = data.token
        localStorage.setItem('token', data.token)
      }
      if (data.refresh) {
        localStorage.setItem('refresh_token', data.refresh)
      }

      // 保存用户信息
      if (data.user) {
        user.value = data.user
      }

      message.success('注册成功')
      return true
    } catch (error: any) {
      message.error(error.message || '注册失败')
      return false
    }
  }

  // 登出
  const logout = async () => {
    try {
      await authApi.logout()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      user.value = null
      token.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('refresh_token')
      message.success('已退出登录')
    }
  }

  return {
    user,
    token,
    isAuthenticated,
    init,
    login,
    register,
    logout
  }
})