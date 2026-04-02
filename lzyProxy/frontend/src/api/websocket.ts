import { WS_CONFIG } from '@/utils/constants'

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8889/ws'

export class WebSocketService {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private messageHandlers: Map<string, ((data: any) => void)[]> = new Map()
  private taskId: number | null = null

  constructor() {
    // 初始空
  }

  // 连接到WebSocket服务器
  connect(taskId: number): void {
    this.taskId = taskId
    this.ws = new WebSocket(WS_URL)

    this.ws.onopen = () => {
      console.log('WebSocket connected')
      this.reconnectAttempts = 0

      // 订阅任务
      this.subscribe(taskId)
    }

    this.ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)
        this.handleMessage(message)
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error)
      }
    }

    this.ws.onclose = () => {
      console.log('WebSocket disconnected')
      this.reconnect()
    }

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error)
    }
  }

  // 订阅任务
  private subscribe(taskId: number): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'subscribe',
        task_id: taskId
      }))
    }
  }

  // 取消订阅
  unsubscribe(): void {
    if (this.ws?.readyState === WebSocket.OPEN && this.taskId) {
      this.ws.send(JSON.stringify({
        action: 'unsubscribe',
        task_id: this.taskId
      }))
    }
  }

  // 断开连接
  disconnect(): void {
    this.unsubscribe()
    this.ws?.close()
    this.ws = null
    this.taskId = null
    this.messageHandlers.clear()
  }

  // 重连机制
  private reconnect(): void {
    if (this.reconnectAttempts >= WS_CONFIG.MAX_RECONNECT_ATTEMPTS) {
      console.error('Max reconnection attempts reached')
      return
    }

    this.reconnectAttempts++
    console.log(`Reconnecting... (attempt ${this.reconnectAttempts})`)

    setTimeout(() => {
      if (this.taskId) {
        this.connect(this.taskId)
      }
    }, WS_CONFIG.RECONNECT_INTERVAL)
  }

  // 处理消息
  private handleMessage(message: any): void {
    const { type } = message
    console.log('WebSocket received message:', { type, message })

    if (this.messageHandlers.has(type)) {
      const handlers = this.messageHandlers.get(type) || []
      console.log(`WebSocket handlers for type '${type}':`, handlers.length)
      // 传递完整消息（message 本身就是要处理的数据）
      handlers.forEach(handler => handler(message))
    }

    // 同时触发通用消息处理器
    if (this.messageHandlers.has('*')) {
      const handlers = this.messageHandlers.get('*') || []
      handlers.forEach(handler => handler(message))
    }
  }

  // 注册消息处理器
  on(type: string, handler: (data: any) => void): void {
    if (!this.messageHandlers.has(type)) {
      this.messageHandlers.set(type, [])
    }
    this.messageHandlers.get(type)?.push(handler)
  }

  // 移除消息处理器
  off(type: string, handler: (data: any) => void): void {
    if (this.messageHandlers.has(type)) {
      const handlers = this.messageHandlers.get(type) || []
      const index = handlers.indexOf(handler)
      if (index > -1) {
        handlers.splice(index, 1)
      }
    }
  }

  // 检查连接状态
  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }

  // 获取当前任务ID
  getCurrentTaskId(): number | null {
    return this.taskId
  }
}

// 创建单例实例
export const webSocketService = new WebSocketService()