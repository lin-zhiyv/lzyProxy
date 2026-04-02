import request from '@/utils/request'
import type { LoginRequest, RegisterRequest, User } from '@/types'

// 用户登录
export const login = (data: LoginRequest) => {
  return request.post('/users/login/', data)
}

// 用户注册
export const register = (data: RegisterRequest) => {
  return request.post('/users/register/', data)
}

// 用户登出
export const logout = () => {
  return request.post('/users/logout/')
}

// 获取当前用户信息
export const getCurrentUser = (): Promise<User> => {
  return request.get('/users/me/')
}