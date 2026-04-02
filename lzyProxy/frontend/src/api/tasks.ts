import request from '@/utils/request'
import type { CaptureTask, CreateTaskRequest } from '@/types'

// 获取所有抓包任务
export const getTasks = (): Promise<CaptureTask[]> => {
  return request.get('/tasks/')
}

// 获取单个抓包任务
export const getTask = (id: number): Promise<CaptureTask> => {
  return request.get(`/tasks/${id}/`)
}

// 创建抓包任务
export const createTask = (data: CreateTaskRequest): Promise<CaptureTask> => {
  return request.post('/tasks/', data)
}

// 启动抓包任务
export const startTask = (id: number) => {
  return request.put(`/tasks/${id}/start/`)
}

// 停止抓包任务
export const stopTask = (id: number) => {
  return request.put(`/tasks/${id}/stop/`)
}

// 删除抓包任务
export const deleteTask = (id: number) => {
  return request.delete(`/tasks/${id}/`)
}