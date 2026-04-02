import request from '@/utils/request'
import type { HttpRequest, SaveRequestRequest, ReplayResult } from '@/types'

// 获取保存的请求
export const getSavedRequests = (): Promise<HttpRequest[]> => {
  return request.get('/requests/')
}

// 获取单个保存的请求
export const getSavedRequest = (id: string): Promise<HttpRequest> => {
  return request.get(`/requests/${id}/`)
}

// 保存请求
export const saveRequest = (data: SaveRequestRequest): Promise<HttpRequest> => {
  return request.post('/requests/', data)
}

// 更新保存的请求
export const updateSavedRequest = (id: string, data: Partial<SaveRequestRequest>): Promise<HttpRequest> => {
  return request.patch(`/requests/${id}/`, data)
}

// 重放请求
export const replayRequest = (id: string): Promise<{ message: string; result: ReplayResult }> => {
  return request.put(`/requests/${id}/replay/`)
}

// 删除保存的请求
export const deleteSavedRequest = (id: string) => {
  return request.delete(`/requests/${id}/`)
}