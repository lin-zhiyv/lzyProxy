import axios, { type AxiosInstance, type AxiosRequestConfig, type AxiosResponse } from 'axios'
import router from '@/router'

// 从环境变量获取API基础URL
const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

// 创建axios实例
const service: AxiosInstance = axios.create({
  baseURL,
  timeout: 10000,
})

// 从cookie中获取CSRF令牌
const getCookie = (name: string): string | null => {
  const cookieValue = document.cookie
    .split('; ')
    .find(row => row.startsWith(name + '='))
    ?.split('=')[1]
  return cookieValue ? decodeURIComponent(cookieValue) : null
}

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    // 添加 JWT token
    const token = localStorage.getItem('token')
    if (token && config.headers) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    // 添加CSRF令牌
    const csrfToken = getCookie('csrftoken')
    if (csrfToken && config.headers) {
      config.headers['X-CSRFToken'] = csrfToken
    }
    return config
  },
  (error) => {
    console.error('Request error:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response: AxiosResponse) => {
    const res = response.data

    // 成功状态码 (200-299)
    if (response.status >= 200 && response.status < 300) {
      return res
    } else {
      console.error('请求失败:', res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
  },
  (error) => {
    console.error('Response error:', error)

    if (error.response) {
      switch (error.response.status) {
        case 401:
          // 只有在有token的情况下才跳转登录页，避免无限循环
          if (localStorage.getItem('token')) {
            console.error('未授权，请重新登录')
            localStorage.removeItem('token')
            localStorage.removeItem('refresh_token')
            router.push('/login')
          }
          break
        case 403:
          console.error('拒绝访问')
          break
        case 404:
          console.error('请求的资源不存在')
          break
        case 500:
          console.error('服务器内部错误')
          break
        default:
          console.error('请求失败:', error.response.data?.message || '请求失败')
      }
    } else if (error.request) {
      console.error('网络错误，请检查网络连接')
    } else {
      console.error('请求配置错误')
    }

    return Promise.reject(error)
  }
)

export default service