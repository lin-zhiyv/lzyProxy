import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { HttpRequest, ReplayResult } from '@/types'
import * as requestApi from '@/api/requests'
import { createDiscreteApi } from 'naive-ui'

const { message } = createDiscreteApi(['message'])

export const useRequestStore = defineStore('requests', () => {
  // 实时请求（从WebSocket接收）
  const realtimeRequests = ref<HttpRequest[]>([])
  // 保存的请求（从API获取）
  const savedRequests = ref<HttpRequest[]>([])
  // 当前选中的请求
  const currentRequest = ref<HttpRequest | null>(null)
  const isLoading = ref(false)

  // 缓存相关
  const savedRequestsCache = ref<{ data: HttpRequest[]; timestamp: number } | null>(null)
  const CACHE_DURATION = 30 * 1000 // 30秒缓存

  // 最大实时请求数量（防止内存溢出）
  const MAX_REALTIME_REQUESTS = 1000

  // 添加实时请求
  const addRealtimeRequest = (request: HttpRequest) => {
    // 添加到列表开头
    realtimeRequests.value.unshift(request)

    // 限制列表长度
    if (realtimeRequests.value.length > MAX_REALTIME_REQUESTS) {
      realtimeRequests.value = realtimeRequests.value.slice(0, MAX_REALTIME_REQUESTS)
    }
  }

  // 从 URL 解析 host 等字段
  const parseUrlFields = (url: string | undefined) => {
    if (!url) return { host: '', path: '/', query_string: '' }
    try {
      const urlObj = new URL(url)
      return {
        host: urlObj.host,
        path: urlObj.pathname,
        query_string: urlObj.search
      }
    } catch {
      return { host: '', path: '/', query_string: '' }
    }
  }

  // 更新已存在的实时请求（用于合并 request/response）
  const updateRealtimeRequest = (request: HttpRequest) => {
    const index = realtimeRequests.value.findIndex(req => req.id === request.id)
    if (index !== -1) {
      // 合并数据：保留原有的数据，更新 response 数据
      const existing = realtimeRequests.value[index]!
      // 使用 nullish coalescing (??) 避免空字符串被误判
      const mergeField = <T>(existingVal: T | undefined, newVal: T | undefined): T | undefined => {
        return existingVal ?? newVal
      }
      // 如果 request 数据中有 url，解析出 host 等字段
      const urlFields = parseUrlFields(request.url)
      realtimeRequests.value[index] = {
        ...existing,
        ...request,
        // 确保 request 相关字段不被覆盖
        request_headers: mergeField(existing.request_headers, request.request_headers),
        request_body: mergeField(existing.request_body, request.request_body),
        request_time: mergeField(existing.request_time, request.request_time),
        // 确保请求基本信息不被覆盖，优先使用已有的，其次从 URL 解析，最后用新数据的
        host: mergeField(existing.host, urlFields.host) ?? request.host ?? '',
        path: mergeField(existing.path, urlFields.path) ?? request.path ?? '/',
        query_string: mergeField(existing.query_string, urlFields.query_string) ?? request.query_string ?? '',
        method: mergeField(existing.method, request.method),
        url: mergeField(existing.url, request.url),
        // 确保 saved 状态被保留
        saved: existing.saved
      }
    } else {
      // 如果找不到对应的 request，直接添加（可能是 response 先到达）
      // 此时需要从 URL 解析出 host 等字段
      const urlFields = parseUrlFields(request.url)
      const entry: HttpRequest = {
        ...request,
        host: request.host || urlFields.host,
        path: request.path || urlFields.path,
        query_string: request.query_string || urlFields.query_string
      }
      realtimeRequests.value.unshift(entry)
    }
  }

  // 清空实时请求
  const clearRealtimeRequests = () => {
    realtimeRequests.value = []
  }

  // 获取保存的请求
  const fetchSavedRequests = async (force = false) => {
    // 检查缓存
    const now = Date.now()
    if (!force && savedRequestsCache.value && now - savedRequestsCache.value.timestamp < CACHE_DURATION) {
      savedRequests.value = savedRequestsCache.value.data
      return savedRequestsCache.value.data
    }

    isLoading.value = true
    try {
      const data = await requestApi.getSavedRequests()
      // 解析 headers 从 JSON 字符串到对象
      const parsedData = data.map((item: any) => {
        let requestHeaders = item.request_headers
        let responseHeaders = item.response_headers

        // 解析 request_headers
        if (typeof requestHeaders === 'string') {
          try {
            requestHeaders = JSON.parse(requestHeaders)
          } catch {
            requestHeaders = {}
          }
        } else if (!requestHeaders) {
          requestHeaders = {}
        }

        // 解析 response_headers
        if (typeof responseHeaders === 'string') {
          try {
            responseHeaders = JSON.parse(responseHeaders)
          } catch {
            responseHeaders = {}
          }
        } else if (!responseHeaders) {
          responseHeaders = {}
        }

        return {
          ...item,
          request_headers: requestHeaders,
          response_headers: responseHeaders
        }
      })
      savedRequests.value = parsedData
      // 更新缓存
      savedRequestsCache.value = { data: parsedData, timestamp: now }
      return parsedData
    } catch (error: any) {
      message.error(error.message || '获取保存的请求失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 保存请求
  const saveRequest = async (requestData: any) => {
    try {
      const data = await requestApi.saveRequest(requestData)

      // 添加到保存的请求列表
      savedRequests.value.unshift(data)

      // 更新实时请求中的对应项
      const realtimeIndex = realtimeRequests.value.findIndex(req => req.id === requestData.id)
      if (realtimeIndex !== -1) {
        realtimeRequests.value[realtimeIndex]!.saved = true
      }

      // 清除缓存
      savedRequestsCache.value = null
      message.success('请求保存成功')
      return data
    } catch (error: any) {
      message.error(error.message || '保存请求失败')
      throw error
    }
  }

  // 更新保存的请求
  const updateSavedRequest = async (id: string, requestData: any) => {
    try {
      const data = await requestApi.updateSavedRequest(id, requestData)
      // 更新本地状态
      const index = savedRequests.value.findIndex(req => req.id === id)
      if (index !== -1) {
        savedRequests.value[index] = { ...savedRequests.value[index], ...data }
      }
      // 清除缓存
      savedRequestsCache.value = null
      message.success('请求更新成功')
      return data
    } catch (error: any) {
      message.error(error.message || '更新请求失败')
      throw error
    }
  }

  // 重放请求
  const replayRequest = async (id: string): Promise<ReplayResult | null> => {
    try {
      const response = await requestApi.replayRequest(id)
      message.success('请求重放成功')
      return response.result
    } catch (error: any) {
      message.error(error.message || '重放请求失败')
      return null
    }
  }

  // 删除保存的请求
  const deleteSavedRequest = async (id: string) => {
    try {
      await requestApi.deleteSavedRequest(id)

      // 从本地状态移除
      savedRequests.value = savedRequests.value.filter(req => req.id !== id)

      // 清除缓存
      savedRequestsCache.value = null
      message.success('请求删除成功')
      return true
    } catch (error: any) {
      message.error(error.message || '删除请求失败')
      return false
    }
  }

  // 根据ID获取请求
  const getRequestById = (id: string) => {
    // 先在实时请求中查找
    let request = realtimeRequests.value.find(req => req.id === id)
    if (request) return request

    // 然后在保存的请求中查找
    request = savedRequests.value.find(req => req.id === id)
    return request || null
  }

  // 设置当前请求
  const setCurrentRequest = (request: HttpRequest | null) => {
    currentRequest.value = request
  }

  return {
    realtimeRequests,
    savedRequests,
    currentRequest,
    isLoading,
    addRealtimeRequest,
    updateRealtimeRequest,
    clearRealtimeRequests,
    fetchSavedRequests,
    saveRequest,
    updateSavedRequest,
    replayRequest,
    deleteSavedRequest,
    getRequestById,
    setCurrentRequest
  }
})