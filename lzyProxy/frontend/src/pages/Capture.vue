<template>
  <div class="capture-container">
    <!-- 任务管理区域 -->
    <n-card title="抓包任务" size="small">
      <template #header-extra>
        <n-button type="primary" @click="showCreateModal = true">
          <template #icon>
            <n-icon>
              <AddOutline />
            </n-icon>
          </template>
          新建任务
        </n-button>
      </template>

      <!-- 任务列表 -->
      <n-grid :cols="4" :x-gap="16" :y-gap="16" v-if="tasks.length > 0">
        <n-gi v-for="task in tasks" :key="task.id">
          <TaskCard :task="task" @start="handleStartTask" @stop="handleStopTask" @delete="handleDeleteTask" />
        </n-gi>
      </n-grid>

      <n-empty v-else description="暂无抓包任务" size="large">
        <template #icon>
          <n-icon>
            <GlobeOutline />
          </n-icon>
        </template>
        <template #extra>
          <n-button type="primary" @click="showCreateModal = true">
            创建第一个任务
          </n-button>
        </template>
      </n-empty>
    </n-card>

    <!-- 实时请求区域 - 单卡片左右布局 -->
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
        <!-- 左侧：域名树 -->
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

    <!-- 创建任务模态框 -->
    <n-modal v-model:show="showCreateModal" preset="dialog" title="创建抓包任务">
      <template #header>
        <div>创建抓包任务</div>
      </template>
      <template #default>
        <n-form ref="createFormRef" :model="newTask" :rules="createRules">
          <n-form-item label="任务名称" path="name">
            <n-input
              v-model:value="newTask.name"
              placeholder="请输入任务名称"
              @keydown.enter="createTask"
            />
          </n-form-item>
        </n-form>
      </template>
      <template #action>
        <n-space justify="end">
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button type="primary" :loading="creatingTask" @click="createTask">创建</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 保存请求命名对话框 -->
    <SaveNameDialog
      v-model:show="showSaveNameDialog"
      @confirm="handleSaveNameConfirm"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useTaskStore } from '@/stores/tasks'
import { useRequestStore } from '@/stores/requests'
import { webSocketService } from '@/api/websocket'
import TaskCard from '@/components/capture/TaskCard.vue'
import RequestList from '@/components/capture/RequestList.vue'
import RequestDetail from '@/components/capture/RequestDetail.vue'
import SaveNameDialog from '@/components/common/SaveNameDialog.vue'
import {
  NCard,
  NButton,
  NIcon,
  NGrid,
  NGi,
  NEmpty,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NSpace,
  useMessage,
  type FormInst,
  type FormRules
} from 'naive-ui'
import { AddOutline, GlobeOutline } from '@vicons/ionicons5'
import type { CaptureTask, HttpRequest } from '@/types'

const taskStore = useTaskStore()
const requestStore = useRequestStore()
const messageApi = useMessage()

// 状态
const showCreateModal = ref(false)
const creatingTask = ref(false)
const loadingRequests = ref(false)
const currentRequest = ref<HttpRequest | null>(null)
const createFormRef = ref<FormInst | null>(null)
const showSaveNameDialog = ref(false)
const pendingSaveRequest = ref<HttpRequest | null>(null)

const newTask = ref({
  name: ''
})

const createRules: FormRules = {
  name: [
    { required: true, message: '请输入任务名称', trigger: 'blur' },
    { min: 2, max: 20, message: '任务名称长度在2到20个字符之间', trigger: 'blur' }
  ]
}

// 计算属性
const tasks = computed(() => taskStore.tasks)
const realtimeRequests = computed(() => requestStore.realtimeRequests)

// 生命周期
onMounted(() => {
  loadTasks()
})

onUnmounted(() => {
  webSocketService.disconnect()
})

// 加载任务
const loadTasks = async () => {
  try {
    await taskStore.fetchTasks()
    // 加载完成后设置WebSocket连接
    setupWebSocket()
  } catch (error) {
    messageApi.error('加载任务失败')
    console.error('Failed to load tasks:', error)
  }
}

// 设置WebSocket
const setupWebSocket = () => {
  // 如果有运行中的任务，自动连接第一个
  const runningTasks = taskStore.runningTasks
  if (runningTasks.length > 0) {
    const firstRunningTask = runningTasks[0]!
    webSocketService.connect(firstRunningTask.id)
  }

  // 监听WebSocket消息（已在全局监听）
}

// 创建任务
const createTask = async () => {
  try {
    await createFormRef.value?.validate()
    creatingTask.value = true

    await taskStore.createTask({
      name: newTask.value.name
    })

    showCreateModal.value = false
    newTask.value.name = ''
  } catch (error) {
    messageApi.error('创建任务失败')
    console.error('Failed to create task:', error)
  } finally {
    creatingTask.value = false
  }
}

// 启动任务
const handleStartTask = async (id: number) => {
  try {
    await taskStore.startTask(id)
    // 启动成功后连接到WebSocket
    webSocketService.connect(id)
  } catch (error) {
    messageApi.error('启动任务失败')
    console.error('Failed to start task:', error)
  }
}

// 停止任务
const handleStopTask = async (id: number) => {
  try {
    await taskStore.stopTask(id)
    // 停止后断开WebSocket
    if (webSocketService.getCurrentTaskId() === id) {
      webSocketService.disconnect()
    }
  } catch (error) {
    messageApi.error('停止任务失败')
    console.error('Failed to stop task:', error)
  }
}

// 删除任务
const handleDeleteTask = async (id: number) => {
  try {
    await taskStore.deleteTask(id)
    // 如果删除的是当前连接的任务，断开WebSocket
    if (webSocketService.getCurrentTaskId() === id) {
      webSocketService.disconnect()
    }
  } catch (error) {
    messageApi.error('删除任务失败')
    console.error('Failed to delete task:', error)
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

// 监听WebSocket消息
// 调试：监听所有消息
webSocketService.on('*', (data: any) => {
  console.log('Capture.vue received * event, type:', data.type)
})

webSocketService.on('request', (data: any) => {
  console.log('Capture.vue received request event:', data)
  // 转换 mitmproxy 数据为 HttpRequest 格式
  try {
    // 安全解析 URL
    let host = ''
    let path = '/'
    let query_string = ''
    if (data.url) {
      try {
        const urlObj = new URL(data.url)
        host = urlObj.host
        path = urlObj.pathname
        query_string = urlObj.search
      } catch (e) {
        console.warn('Invalid URL:', data.url)
      }
    }

    // 使用相同的 ID 基础（不含 -request/-response 后缀）
    const request: HttpRequest = {
      id: `${data.task_id}-${data.timestamp}`,
      task_id: data.task_id,
      method: data.method || 'GET',
      url: data.url || '',
      host,
      path,
      query_string,
      request_headers: data.headers || {},
      request_body: data.body,
      request_time: data.timestamp ? new Date(data.timestamp * 1000).toISOString() : '',
      saved: false
    }
    console.log('Capture.vue adding request to store:', request)
    requestStore.addRealtimeRequest(request)
  } catch (e) {
    console.error('Capture.vue error processing request:', e)
  }
})

webSocketService.on('response', (data: any) => {
  console.log('Capture.vue received response event:', data)
  // 转换 mitmproxy 数据为 HttpRequest 格式
  try {
    // 安全解析 URL
    let host = ''
    let path = '/'
    let query_string = ''
    if (data.url) {
      try {
        const urlObj = new URL(data.url)
        host = urlObj.host
        path = urlObj.pathname
        query_string = urlObj.search
      } catch (e) {
        console.warn('Invalid URL:', data.url)
      }
    }

    // 使用与 request 相同的 ID
    const responseData: HttpRequest = {
      id: `${data.task_id}-${data.timestamp}`,
      task_id: data.task_id,
      method: data.method || 'GET',
      url: data.url || '',
      host,
      path,
      query_string,
      response_status: data.status_code,
      response_headers: data.headers || {},
      response_body: data.body,
      response_time: data.timestamp ? new Date(data.timestamp * 1000).toISOString() : '',
      duration: data.request_time_ms,
      saved: false
    }
    console.log('Capture.vue updating response in store:', responseData)
    // 更新已存在的 request 条目（而非创建新条目）
    requestStore.updateRealtimeRequest(responseData)
  } catch (e) {
    console.error('Capture.vue error processing response:', e)
  }
})
</script>

<style scoped>
.capture-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.capture-container :deep(.n-card) {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
  margin-bottom: 24px;
}

.capture-container :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 16px 16px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.capture-container :deep(.n-card-header__main) {
  color: #ffffff !important;
  font-weight: 600;
}

.capture-container :deep(.n-card__content) {
  padding: 20px;
}

.capture-container :deep(.n-button) {
  color: #ffffff;
}

.capture-container :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
}

.capture-container :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

.capture-container :deep(.n-input) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  color: #ffffff;
}

.capture-container :deep(.n-input .n-input__input-el) {
  color: #ffffff;
}

.capture-container :deep(.n-input .n-input__placeholder) {
  color: rgba(255, 255, 255, 0.45);
}

.capture-container :deep(.n-input:focus) {
  border-color: #60a5fa;
}

.request-panel {
  margin-top: 24px;
}

.request-container {
  display: flex;
  gap: 16px;
  height: calc(100vh - 280px);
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
  overflow: hidden;
  display: flex;
  flex-direction: column;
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