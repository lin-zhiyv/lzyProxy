import request from '@/utils/request'
import type {
  InterceptRule,
  CreateRuleRequest,
  UpdateRuleRequest,
  ValidationResult,
  TestResult,
  TestRequest,
  ExportResult,
  ImportResult
} from '@/types'

// 获取规则列表
export const getRules = (): Promise<InterceptRule[]> => {
  return request.get('/rules/')
}

// 获取单个规则
export const getRule = (id: number): Promise<InterceptRule> => {
  return request.get(`/rules/${id}/`)
}

// 创建规则
export const createRule = (data: CreateRuleRequest): Promise<InterceptRule> => {
  return request.post('/rules/', data)
}

// 更新规则
export const updateRule = (id: number, data: UpdateRuleRequest): Promise<InterceptRule> => {
  return request.put(`/rules/${id}/`, data)
}

// 删除规则
export const deleteRule = (id: number) => {
  return request.delete(`/rules/${id}/`)
}

// 切换规则启用状态
export const toggleRule = (id: number, is_active: boolean): Promise<InterceptRule> => {
  return request.patch(`/rules/${id}/`, { is_active })
}

// 验证规则
export const validateRule = (
  conditions: any,
  actions: any
): Promise<ValidationResult> => {
  return request.post('/rules/validate/', { conditions, actions })
}

// 测试规则
export const testRule = (
  testRequest: TestRequest,
  ruleId?: number,
  inlineConditions?: any,
  inlineActions?: any
): Promise<TestResult> => {
  return request.post('/rules/test/', {
    request: testRequest,
    rule_id: ruleId,
    conditions: inlineConditions,
    actions: inlineActions
  })
}

// 导出规则
export const exportRules = (): Promise<ExportResult> => {
  return request.get('/rules/export/')
}

// 导入规则
export const importRules = (
  rules: any[],
  overwrite = false
): Promise<ImportResult> => {
  return request.post('/rules/import/', { rules, overwrite })
}
