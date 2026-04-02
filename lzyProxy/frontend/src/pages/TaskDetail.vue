<template>
  <div class="task-detail-container">
    <n-card v-if="task" title="任务详情" size="small">
      <template #header-extra>
        <n-space>
          <n-button
            v-if="task.status === 'stopped'"
            type="primary"
            @click="handleStart"
            :loading="loading"
          >
            启动任务
          </n-button>
          <n-button
            v-else-if="task.status === 'running'"
            type="warning"
            @click="handleStop"
            :loading="loading"
          >
            停止任务
          </n-button>
          <n-button
            type="error"
            @click="handleDelete"
            :loading="deleting"
          >
            删除任务
          </n-button>
        </n-space>
      </template>

      <!-- 任务信息 -->
      <n-descriptions label-placement="left" bordered size="small" :column="2">
        <n-descriptions-item label="任务名称">
          {{ task.name }}
        </n-descriptions-item>
        <n-descriptions-item label="端口">
          {{ task.port }}
        </n-descriptions-item>
        <n-descriptions-item label="状态">
          <n-tag :type="statusType">
            {{ statusLabel }}
          </n-tag>
        </n-descriptions-item>
        <n-descriptions-item label="进程ID">
          {{ task.process_id || '无' }}
        </n-descriptions-item>
        <n-descriptions-item label="创建时间">
          {{ formatTime(task.created_at) }}
        </n-descriptions-item>
        <n-descriptions-item label="更新时间">
          {{ formatTime(task.updated_at) }}
        </n-descriptions-item>
      </n-descriptions>

      <!-- 代理配置信息 -->
      <n-divider />
      <n-h3>代理配置</n-h3>
      <n-alert type="info" :show-icon="false">
        <n-space vertical>
          <p>将设备代理配置到以下地址即可开始抓包：</p>
          <n-code language="bash" :code="proxyConfig" />
          <p>或使用命令行：</p>
          <n-code language="bash" :code="curlExample" />
        </n-space>
      </n-alert>
    </n-card>

    <!-- 实时请求面板 - 左右布局 -->
    <n-card title="请求面板" size="small" class="request-panel">
      <template #header-extra>
        <n-space>
          <n-button size="small" @click="handleSaveRequest" :disabled="!currentRequest">
            保存请求
          </n-button>
          <n-button size="small" @click="clearRequests">
            清空列表
          </n-button>
        </n-space>
      </template>

      <div class="request-container">
        <!-- 左侧：请求列表 -->
        <div class="request-list-pane">
          <RequestList
            :requests="realtimeRequests"
            :loading="loadingRequests"
            @clear="clearRequests"
            @save="saveRequest"
            @row-click="handleRequestClick"
          />
        </div>
        <!-- 右侧：请求详情 -->
        <div class="request-detail-pane">
          <RequestDetail :request="currentRequest" />
        </div>
      </div>
    </n-card>

    <!-- 保存请求命名对话框 -->
    <SaveNameDialog
      v-model:show="showSaveNameDialog"
      @confirm="handleSaveNameConfirm"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTaskStore } from '@/stores/tasks'
import { useRequestStore } from '@/stores/requests'
import { webSocketService } from '@/api/websocket'
import RequestList from '@/components/capture/RequestList.vue'
import RequestDetail from '@/components/capture/RequestDetail.vue'
import SaveNameDialog from '@/components/common/SaveNameDialog.vue'
import {
  NCard,
  NButton,
  NSpace,
  NDescriptions,
  NDescriptionsItem,
  NTag,
  NDivider,
  NH3,
  NAlert,
  NCode,
  useMessage
} from 'naive-ui'
import type { CaptureTask, HttpRequest } from '@/types'
import { TASK_STATUS_LABELS } from '@/utils/constants'
import { formatTime } from '@/utils/format'

const route = useRoute()
const router = useRouter()
const taskStore = useTaskStore()
const requestStore = useRequestStore()
const messageApi = useMessage()

const task = ref<CaptureTask | null>(null)
const loading = ref(false)
const deleting = ref(false)
const loadingRequests = ref(false)
const currentRequest = ref<HttpRequest | null>(null)
const showSaveNameDialog = ref(false)
const pendingSaveRequest = ref<HttpRequest | null>(null)

const taskId = computed(() => parseInt(route.params.id as string))

// 状态标签
const statusLabel = computed(() => {
  if (!task.value) return '未知'
  return TASK_STATUS_LABELS[task.value.status as keyof typeof TASK_STATUS_LABELS]?.label || '未知'
})

const statusType = computed(() => {
  if (!task.value) return 'default'
  return TASK_STATUS_LABELS[task.value.status as keyof typeof TASK_STATUS_LABELS]?.type || 'default'
})

// 代理配置
const proxyConfig = computed(() => {
  if (!task.value) return ''
  return `代理服务器: 127.0.0.1:${task.value.port}`
})

const curlExample = computed(() => {
  if (!task.value) return ''
  return `curl -x http://127.0.0.1:${task.value.port} http://example.com`
})

// 实时请求
const realtimeRequests = computed(() => requestStore.realtimeRequests)

// 生命周期
onMounted(() => {
  loadTask()
  setupWebSocket()
})

onUnmounted(() => {
  webSocketService.disconnect()
})

// 加载任务
const loadTask = async () => {
  try {
    await taskStore.fetchTask(taskId.value)
    task.value = taskStore.currentTask
    messageApi.success('任务详情加载成功')
  } catch (error) {
    console.error('Failed to load task:', error)
    messageApi.error('加载任务详情失败')
    router.push('/capture')
  }
}

// 设置WebSocket
const setupWebSocket = () => {
  if (task.value?.status === 'running') {
    webSocketService.connect(taskId.value)
  }

  // 监听消息
  webSocketService.on('request', (data: any) => {
    // 转换 mitmproxy 数据为 HttpRequest 格式
    try {
      const urlFields = parseUrl(data.url)
      const request: HttpRequest = {
        id: `${data.task_id}-${data.timestamp}`,
        task_id: data.task_id,
        method: data.method || 'GET',
        url: data.url || '',
        host: urlFields.host,
        path: urlFields.path,
        query_string: urlFields.query_string,
        request_headers: data.headers || {},
        request_body: data.body,
        request_time: data.timestamp ? new Date(data.timestamp * 1000).toISOString() : '',
        saved: false
      }
      requestStore.addRealtimeRequest(request)
    } catch (e) {
      console.error('TaskDetail: error processing request:', e)
    }
  })

  webSocketService.on('response', (data: any) => {
    // 转换 mitmproxy 数据为 HttpRequest 格式
    try {
      const urlFields = parseUrl(data.url)
      const responseData: HttpRequest = {
        id: `${data.task_id}-${data.timestamp}`,
        task_id: data.task_id,
        method: data.method || 'GET',
        url: data.url || '',
        host: urlFields.host,
        path: urlFields.path,
        query_string: urlFields.query_string,
        response_status: data.status_code,
        response_headers: data.headers || {},
        response_body: data.body,
        response_time: data.timestamp ? new Date(data.timestamp * 1000).toISOString() : '',
        duration: data.request_time_ms,
        saved: false
      }
      requestStore.updateRealtimeRequest(responseData)
    } catch (e) {
      console.error('TaskDetail: error processing response:', e)
    }
  })
}

// 解析 URL 提取 host, path, query_string
const parseUrl = (url: string | undefined) => {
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

// 启动任务
const handleStart = async () => {
  if (!task.value) return

  loading.value = true
  try {
    await taskStore.startTask(task.value.id)
    messageApi.success('任务启动成功')
    await loadTask() // 重新加载任务信息

    // 连接到WebSocket
    webSocketService.connect(task.value.id)
  } catch (error) {
    console.error('Failed to start task:', error)
    messageApi.error('启动任务失败')
  } finally {
    loading.value = false
  }
}

// 停止任务
const handleStop = async () => {
  if (!task.value) return

  loading.value = true
  try {
    await taskStore.stopTask(task.value.id)
    messageApi.success('任务停止成功')
    await loadTask() // 重新加载任务信息

    // 断开WebSocket
    webSocketService.disconnect()
  } catch (error) {
    console.error('Failed to stop task:', error)
    messageApi.error('停止任务失败')
  } finally {
    loading.value = false
  }
}

// 删除任务
const handleDelete = async () => {
  if (!task.value) return

  deleting.value = true
  try {
    await taskStore.deleteTask(task.value.id)
    messageApi.success('任务删除成功')
    router.push('/capture')
  } catch (error) {
    console.error('Failed to delete task:', error)
    messageApi.error('删除任务失败')
  } finally {
    deleting.value = false
  }
}

// 清空请求
const clearRequests = () => {
  requestStore.clearRealtimeRequests()
}

// 保存请求（弹出命名对话框）
const saveRequest = (request: HttpRequest) => {
  pendingSaveRequest.value = request
  showSaveNameDialog.value = true
}

// 处理保存名称确认
const handleSaveNameConfirm = async (name: string) => {
  if (!pendingSaveRequest.value) return
  try {
    await requestStore.saveRequest({
      name,
      task_id: pendingSaveRequest.value.task_id,
      request_method: pendingSaveRequest.value.method || 'GET',
      request_url: pendingSaveRequest.value.url || '',
      request_headers: JSON.stringify(pendingSaveRequest.value.request_headers || {}),
      request_body: pendingSaveRequest.value.request_body,
      response_status: pendingSaveRequest.value.response_status,
      response_headers: JSON.stringify(pendingSaveRequest.value.response_headers || {}),
      response_body: pendingSaveRequest.value.response_body,
      duration: pendingSaveRequest.value.duration
    })
    pendingSaveRequest.value = null
  } catch (error) {
    console.error('Failed to save request:', error)
  }
}

// 处理请求点击
const handleRequestClick = (request: HttpRequest) => {
  currentRequest.value = request
  requestStore.setCurrentRequest(request)
}

// 保存当前请求（弹出命名对话框）
const handleSaveRequest = () => {
  if (!currentRequest.value) return
  pendingSaveRequest.value = currentRequest.value
  showSaveNameDialog.value = true
}
</script>

<style scoped>
.task-detail-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.task-detail-container :deep(.n-card) {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
  margin-bottom: 24px;
}

.task-detail-container :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 16px 16px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.task-detail-container :deep(.n-card-header__main) {
  color: #ffffff !important;
  font-weight: 600;
}

.task-detail-container :deep(.n-card__content) {
  padding: 20px;
}

.task-detail-container :deep(.n-button) {
  color: #ffffff;
}

.task-detail-container :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
}

.task-detail-container :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

.task-detail-container :deep(.n-h3) {
  color: #ffffff !important;
}

.task-detail-container :deep(.n-descriptions) {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
}

.task-detail-container :deep(.n-descriptions-table) {
  background: rgba(255, 255, 255, 0.05);
}

.task-detail-container :deep(.n-descriptions th) {
  color: rgba(255, 255, 255, 0.75) !important;
  background: rgba(255, 255, 255, 0.03) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

.task-detail-container :deep(.n-descriptions td) {
  color: rgba(255, 255, 255, 0.9) !important;
  background: rgba(255, 255, 255, 0.05) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

.task-detail-container :deep(table th) {
  color: rgba(255, 255, 255, 0.75) !important;
  background: rgba(255, 255, 255, 0.03) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

.task-detail-container :deep(table td) {
  color: rgba(255, 255, 255, 0.9) !important;
  background: rgba(255, 255, 255, 0.05) !important;
  border-color: rgba(255, 255, 255, 0.1) !important;
}

.task-detail-container :deep(.n-alert) {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.15);
}

.task-detail-container :deep(.n-alert__title) {
  color: #ffffff;
}

.task-detail-container :deep(.n-code) {
  background: rgba(0, 0, 0, 0.3);
  color: #ffffff;
}

.request-panel {
  margin-top: 24px;
}

.request-container {
  display: flex;
  gap: 16px;
  height: calc(100vh - 450px);
  min-height: 400px;
}

.request-list-pane {
  width: 380px;
  flex-shrink: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.request-detail-pane {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.request-list-pane :deep(.request-list),
.request-detail-pane :deep(.request-detail) {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.request-list-pane :deep(.search-bar),
.request-list-pane :deep(.tree-container) {
  flex-shrink: 0;
}

.request-list-pane :deep(.tree-container) {
  flex: 1;
  overflow: hidden;
}

.request-detail-pane :deep(.n-tabs) {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.request-detail-pane :deep(.n-tabs-nav) {
  flex-shrink: 0;
}

.request-detail-pane :deep(.n-tabs-pane-wrapper) {
  flex: 1;
  overflow: hidden;
}

.request-detail-pane :deep(.n-tab-pane) {
  height: 100%;
  overflow-y: auto;
  padding: 16px 0 0 0;
}

.request-detail-pane :deep(.tab-content) {
  max-height: none;
  overflow-y: visible;
  padding-right: 8px;
}
</style>