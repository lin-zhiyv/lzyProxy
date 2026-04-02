// HTTP方法
export const HTTP_METHODS = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']

// 任务状态
export const TASK_STATUS = {
  STOPPED: 'stopped',
  RUNNING: 'running',
  ERROR: 'error'
} as const

// 任务状态标签
export const TASK_STATUS_LABELS: Record<string, { label: string; type: string }> = {
  stopped: { label: '已停止', type: 'default' },
  running: { label: '运行中', type: 'success' },
  error: { label: '错误', type: 'error' }
}

// 请求状态码颜色
export const STATUS_COLORS = {
  1: 'default',
  2: 'success',
  3: 'info',
  4: 'warning',
  5: 'error'
} as const

// 默认端口范围
export const DEFAULT_PORT_RANGE = {
  MIN: 8000,
  MAX: 9999
}

// 分页配置
export const PAGINATION_CONFIG = {
  PAGE_SIZE: 20,
  PAGE_SIZE_OPTIONS: [10, 20, 50, 100]
}

// WebSocket配置
export const WS_CONFIG = {
  RECONNECT_INTERVAL: 3000, // 重连间隔（毫秒）
  MAX_RECONNECT_ATTEMPTS: 5 // 最大重连次数
}

// 弱网配置默认值
export const WEAK_NETWORK_DEFAULTS = {
  PACKET_LOSS: 0,
  LATENCY: 0,
  BANDWIDTH_LIMIT: 0
}

// 拦截规则条件类型
export const RULE_CONDITION_TYPES = [
  { value: 'url_contains', label: 'URL包含' },
  { value: 'url_matches', label: 'URL匹配正则' },
  { value: 'method_equals', label: '方法等于' },
  { value: 'header_contains', label: '请求头包含' }
]

// 字段路径选项
export const RULE_FIELD_PATHS = [
  { value: 'request.url', label: '请求 URL' },
  { value: 'request.method', label: '请求方法' },
  { value: 'request.header.*', label: '请求头 (通用)' },
  { value: 'request.body', label: '请求体' },
  { value: 'request.query.*', label: '查询参数' },
  { value: 'response.status_code', label: '响应状态码' },
  { value: 'response.header.*', label: '响应头 (通用)' },
  { value: 'response.body', label: '响应体' }
]

// 条件操作符
export const CONDITION_OPERATORS = [
  { value: 'equals', label: '等于' },
  { value: 'not_equals', label: '不等于' },
  { value: 'contains', label: '包含' },
  { value: 'not_contains', label: '不包含' },
  { value: 'starts_with', label: '开头是' },
  { value: 'ends_with', label: '结尾是' },
  { value: 'regex_match', label: '正则匹配' },
  { value: 'regex_not_match', label: '正则不匹配' },
  { value: 'greater_than', label: '大于' },
  { value: 'less_than', label: '小于' },
  { value: 'exists', label: '存在' },
  { value: 'not_exists', label: '不存在' }
]

// 动作类型
export const ACTION_TYPES = [
  { value: 'pass', label: '放行' },
  { value: 'block', label: '阻断' },
  { value: 'delay', label: '延迟' },
  { value: 'set_header', label: '设置请求头' },
  { value: 'add_header', label: '添加请求头' },
  { value: 'delete_header', label: '删除请求头' },
  { value: 'set_body', label: '设置Body' },
  { value: 'replace', label: '替换内容' },
  { value: 'set_query_param', label: '设置查询参数' },
  { value: 'add_query_param', label: '添加查询参数' },
  { value: 'delete_query_param', label: '删除查询参数' },
  { value: 'set_status_code', label: '设置状态码' }
]

// 逻辑操作符
export const LOGIC_OPERATORS = [
  { value: 'single', label: '单个条件' },
  { value: 'and', label: '并且 (AND)' },
  { value: 'or', label: '或者 (OR)' },
  { value: 'not', label: '取反 (NOT)' }
]

// 拦截规则动作类型
export const RULE_ACTION_TYPES = [
  { value: 'modify_url', label: '修改URL' },
  { value: 'modify_header', label: '修改请求头' },
  { value: 'modify_body', label: '修改请求体' },
  { value: 'delay', label: '延迟响应' },
  { value: 'block', label: '阻断请求' }
]