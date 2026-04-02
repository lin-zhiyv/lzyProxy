// 用户相关类型
export interface User {
  id: number;
  username: string;
  email: string;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest extends LoginRequest {
  email: string;
}

// 抓包任务类型
export interface CaptureTask {
  id: number;
  name: string;
  port: number;
  status: 'stopped' | 'running' | 'error';
  process_id?: number;
  created_at: string;
  updated_at: string;
}

export interface CreateTaskRequest {
  name: string;
}

// 请求数据类型
export interface HttpRequest {
  id: string;
  name?: string;
  task_id: number;
  method?: string;
  url?: string;
  host?: string;
  path?: string;
  query_string?: string;
  request_headers?: Record<string, string>;
  request_body?: string;
  request_time?: string;
  response_status?: number;
  response_headers?: Record<string, string>;
  response_body?: string;
  response_time?: string;
  duration?: number;
  saved: boolean;
  created_at?: string;
}

export interface SaveRequestRequest {
  name: string;
  task_id: number;
  request_method: string;
  request_url: string;
  request_headers: string;
  request_body?: string;
  response_status?: number;
  response_headers?: string;
  response_body?: string;
  duration?: number;
}

// 重放结果类型
export interface ReplayResult {
  original_status: number;
  replay_status: number;
  original_body: string;
  replay_body: string;
}

// 拦截规则条件节点
export interface ConditionNode {
  type: 'condition' | 'logic'
  // condition 类型
  field?: string      // request.url, request.method, response.status_code 等
  operator?: string   // equals, contains, regex_match, greater_than 等
  value?: any
  // logic 类型 (使用 operator 字段)
  children?: ConditionNode[]  // and/or 使用
  child?: ConditionNode       // not 使用
}

// 动作节点
export interface ActionNode {
  type: string        // pass, block, delay, set_header, replace 等
  target?: string     // request, response
  key?: string        // 头部名称
  value?: any         // 设置的值
  pattern?: string    // 替换的pattern
  replacement?: string
  milliseconds?: number
}

// 拦截规则类型
export interface InterceptRule {
  id: number;
  name: string;
  is_active: boolean;
  conditions: ConditionNode;
  actions: ActionNode[];
  created_at: string;
}

export interface CreateRuleRequest {
  name: string;
  is_active: boolean;
  conditions: ConditionNode;
  actions: ActionNode[];
}

export interface UpdateRuleRequest extends Partial<CreateRuleRequest> {}

// 请求数据结构（用于测试规则）
export interface TestRequest {
  url: string
  method: string
  headers: Record<string, string>
  body?: string
  status_code?: number
  response_headers?: Record<string, string>
  response_body?: string
}

// 验证结果
export interface ValidationResult {
  valid: boolean
  errors: Array<{ field: string; message: string }>
}

// 测试结果
export interface TestResult {
  matched: boolean
  actions: ActionNode[]
  error?: string
}

// 导出规则结果
export interface ExportResult {
  count: number
  rules: InterceptRule[]
}

// 导入规则结果
export interface ImportResult {
  imported: number
  failed: number
  errors: any[]
}

// 弱网配置类型
export interface WeakNetworkConfig {
  id: number;
  is_active: boolean;
  loss_rate: number; // 丢包率百分比
  delay_ms: number; // 延迟毫秒
  upload_speed: number; // 上传带宽 KB/s
  download_speed: number; // 下载带宽 KB/s
  created_at: string;
}

export interface CreateWeakNetworkRequest {
  is_active: boolean;
  loss_rate: number;
  delay_ms: number;
  upload_speed: number;
  download_speed: number;
}

// WebSocket消息类型
export interface WebSocketMessage {
  type: 'request' | 'response' | 'error' | 'status';
  data: any;
  task_id: number;
  timestamp: string;
}