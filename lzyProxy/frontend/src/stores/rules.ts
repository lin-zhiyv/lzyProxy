import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { InterceptRule, CreateRuleRequest, UpdateRuleRequest } from '@/types'
import * as ruleApi from '@/api/rules'
import { createDiscreteApi } from 'naive-ui'

const { message } = createDiscreteApi(['message'])

export const useRuleStore = defineStore('rules', () => {
  const rules = ref<InterceptRule[]>([])
  const isLoading = ref(false)

  // 缓存相关
  const rulesCache = ref<{ data: InterceptRule[]; timestamp: number } | null>(null)
  const CACHE_DURATION = 30 * 1000 // 30秒缓存

  // 获取所有规则
  const fetchRules = async (force = false) => {
    // 检查缓存
    const now = Date.now()
    if (!force && rulesCache.value && now - rulesCache.value.timestamp < CACHE_DURATION) {
      rules.value = rulesCache.value.data
      return rulesCache.value.data
    }

    isLoading.value = true
    try {
      const data = await ruleApi.getRules()
      // 解析 conditions 和 actions 从 JSON 字符串到对象
      const parsedData = data.map((item: any) => {
        return parseRuleItem(item)
      })
      rules.value = parsedData
      // 更新缓存
      rulesCache.value = { data: parsedData, timestamp: now }
      return parsedData
    } catch (error: any) {
      message.error(error.message || '获取规则列表失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 创建规则
  const createRule = async (ruleData: CreateRuleRequest) => {
    isLoading.value = true
    try {
      const data = await ruleApi.createRule(ruleData)
      // 解析 conditions 和 actions
      const parsed = parseRuleItem(data)
      rules.value.push(parsed)
      // 清除缓存
      rulesCache.value = null
      message.success('规则创建成功')
      return parsed
    } catch (error: any) {
      message.error(error.message || '创建规则失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 更新规则
  const updateRule = async (id: number, ruleData: UpdateRuleRequest) => {
    isLoading.value = true
    try {
      const data = await ruleApi.updateRule(id, ruleData)
      // 解析 conditions 和 actions
      const parsed = parseRuleItem(data)
      // 更新本地状态
      const index = rules.value.findIndex(r => r.id === id)
      if (index !== -1) {
        rules.value[index] = parsed
      }
      // 清除缓存
      rulesCache.value = null
      message.success('规则更新成功')
      return parsed
    } catch (error: any) {
      message.error(error.message || '更新规则失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 解析单条规则数据
  const parseRuleItem = (item: any) => {
    let conditions = item.conditions
    let actions = item.actions

    // 解析 conditions
    if (typeof conditions === 'string') {
      try {
        conditions = JSON.parse(conditions)
      } catch {
        conditions = { type: 'logic', operator: 'single', children: [{ type: 'condition', field: '', operator: '', value: '' }] }
      }
    } else if (!conditions || typeof conditions !== 'object') {
      conditions = { type: 'logic', operator: 'single', children: [{ type: 'condition', field: '', operator: '', value: '' }] }
    }

    // 解析 actions
    if (typeof actions === 'string') {
      try {
        actions = JSON.parse(actions)
      } catch {
        actions = []
      }
    } else if (!actions || !Array.isArray(actions)) {
      actions = []
    }

    return {
      ...item,
      conditions,
      actions
    }
  }

  // 删除规则
  const deleteRule = async (id: number) => {
    try {
      await ruleApi.deleteRule(id)
      // 从本地状态移除
      rules.value = rules.value.filter(r => r.id !== id)
      // 清除缓存
      rulesCache.value = null
      message.success('规则删除成功')
      return true
    } catch (error: any) {
      message.error(error.message || '删除规则失败')
      return false
    }
  }

  // 切换规则状态
  const toggleRuleStatus = async (id: number, is_active: boolean) => {
    try {
      await ruleApi.toggleRule(id, is_active)
      // 更新本地状态
      const index = rules.value.findIndex(r => r.id === id)
      if (index !== -1) {
        rules.value[index]!.is_active = is_active
      }
      // 清除缓存
      rulesCache.value = null
      message.success(is_active ? '规则已启用' : '规则已禁用')
      return true
    } catch (error: any) {
      message.error(error.message || '切换规则状态失败')
      return false
    }
  }

  return {
    rules,
    isLoading,
    fetchRules,
    createRule,
    updateRule,
    deleteRule,
    toggleRuleStatus
  }
})
