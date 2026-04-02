<template>
  <div class="saved-requests-container">
    <n-card title="保存的请求" size="small">
      <template #header-extra>
        <n-space>
          <n-button @click="loadRequests" :loading="loading">
            <template #icon>
              <n-icon>
                <RefreshOutline />
              </n-icon>
            </template>
            刷新
          </n-button>
        </n-space>
      </template>

      <n-data-table
        :columns="columns"
        :data="requests"
        :loading="loading"
        :row-key="(row: any) => row.id"
        :max-height="500"
        virtual-scroll
        @update:checked-row-keys="handleCheck"
      >
        <template #empty>
          <n-empty description="暂无保存的请求" size="large">
            <template #icon>
              <n-icon>
                <ArchiveOutline />
              </n-icon>
            </template>
            <template #extra>
              <n-button type="primary" @click="goToCapture">
                去抓包页面保存请求
              </n-button>
            </template>
          </n-empty>
        </template>
      </n-data-table>

      <!-- 批量操作 -->
      <n-space v-if="checkedRequests.length > 0" class="batch-actions" justify="end">
        <n-button @click="clearSelection">取消选择</n-button>
        <n-button type="error" @click="deleteSelected" :loading="deleting">
          删除选中 ({{ checkedRequests.length }})
        </n-button>
      </n-space>
    </n-card>

    <!-- 详情弹窗 -->
    <n-modal
      v-model:show="showDetailModal"
      preset="dialog"
      :title="detailModalTitle"
      style="width: 900px; max-width: 90vw;"
      @positive-click="handleDetailConfirm"
    >
      <template #header>
        <div>{{ detailModalTitle }}</div>
      </template>
      <n-tabs type="line" animated>
        <n-tab-pane name="request" tab="请求信息">
          <div class="detail-content">
            <div class="detail-row">
              <span class="detail-label">请求名称：</span>
              <n-input
                v-if="isEditing"
                v-model:value="editingData.name"
                placeholder="请输入请求名称"
              />
              <span v-else>{{ currentDetailRequest?.name || '-' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">方法：</span>
              <n-select
                v-if="isEditing"
                v-model:value="editingData.request_method"
                :options="methodOptions"
                style="width: 120px;"
              />
              <span v-else>{{ currentDetailRequest?.request_method || '-' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">URL：</span>
              <n-input
                v-if="isEditing"
                v-model:value="editingData.request_url"
                placeholder="请输入URL"
              />
              <span v-else class="detail-url">{{ currentDetailRequest?.request_url || '-' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">状态码：</span>
              <span>{{ currentDetailRequest?.response_status || '-' }}</span>
            </div>
            <div class="detail-row">
              <span class="detail-label">耗时：</span>
              <span>{{ currentDetailRequest?.duration ? formatDuration(currentDetailRequest.duration) : '-' }}</span>
            </div>
            <div class="detail-section">
              <div class="detail-label">请求头：</div>
              <n-input
                v-if="isEditing"
                v-model:value="editingData.request_headers"
                type="textarea"
                placeholder="请输入请求头（JSON格式）"
                :rows="4"
              />
              <pre v-else class="detail-code">{{ formatJson(currentDetailRequest?.request_headers) }}</pre>
            </div>
            <div class="detail-section">
              <div class="detail-label">请求体：</div>
              <n-input
                v-if="isEditing"
                v-model:value="editingData.request_body"
                type="textarea"
                placeholder="请输入请求体"
                :rows="4"
              />
              <pre v-else class="detail-code">{{ currentDetailRequest?.request_body || '(空)' }}</pre>
            </div>
            <div class="detail-section">
              <div class="detail-label">响应头：</div>
              <pre class="detail-code">{{ formatJson(currentDetailRequest?.response_headers) }}</pre>
            </div>
            <div class="detail-section">
              <div class="detail-label">响应体：</div>
              <pre class="detail-code">{{ currentDetailRequest?.response_body || '(空)' }}</pre>
            </div>
          </div>
        </n-tab-pane>
      </n-tabs>
      <template #action>
        <n-space justify="end">
          <n-button @click="handleDetailCancel">取消</n-button>
          <n-button v-if="!isEditing" type="warning" @click="isEditing = true">编辑</n-button>
          <n-button v-if="!isEditing" type="info" @click="handleReplay">重放</n-button>
          <n-button v-if="isEditing" type="primary" :loading="savingDetail" @click="handleSaveDetail">保存修改</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 重放对比弹窗 -->
    <n-modal
      v-model:show="showReplayModal"
      preset="dialog"
      title="重放对比"
      style="width: 1200px; max-width: 95vw;"
    >
      <template #header>
        <div>重放对比</div>
      </template>
      <div class="replay-compare">
        <div class="replay-panel">
          <div class="replay-panel-header">
            <n-tag type="warning">原始响应</n-tag>
            <span>状态码：{{ replayResult?.original_status || '-' }}</span>
          </div>
          <pre class="replay-panel-content">{{ formatJsonString(replayResult?.original_body) }}</pre>
        </div>
        <div class="replay-panel">
          <div class="replay-panel-header">
            <n-tag type="info">重放响应</n-tag>
            <span>状态码：{{ replayResult?.replay_status || '-' }}</span>
          </div>
          <pre class="replay-panel-content diff-content"><span
            v-for="(seg, idx) in formatAndDiff(replayResult?.original_body, replayResult?.replay_body).diff"
            :key="idx"
            :class="'diff-' + seg.type"
          >{{ seg.value }}
</span></pre>
        </div>
      </div>
      <template #action>
        <n-space justify="end">
          <n-button @click="showReplayModal = false">关闭</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, h } from 'vue'
import { useRouter } from 'vue-router'
import { useRequestStore } from '@/stores/requests'
import {
  NCard,
  NButton,
  NIcon,
  NSpace,
  NDataTable,
  NEmpty,
  NTag,
  NModal,
  NTabs,
  NTabPane,
  NInput,
  NSelect,
  useMessage,
  type DataTableColumns,
  type DataTableRowKey
} from 'naive-ui'
import {
  RefreshOutline,
  ArchiveOutline,
  PlayOutline,
  TrashOutline,
  EyeOutline
} from '@vicons/ionicons5'
import type { HttpRequest, ReplayResult } from '@/types'
import { formatTime, formatDuration } from '@/utils/format'

const router = useRouter()
const requestStore = useRequestStore()
const messageApi = useMessage()

const loading = ref(false)
const deleting = ref(false)
const savingDetail = ref(false)
const checkedRequests = ref<DataTableRowKey[]>([])
const showDetailModal = ref(false)
const showReplayModal = ref(false)
const isEditing = ref(false)
const currentDetailRequest = ref<HttpRequest | null>(null)
const replayResult = ref<ReplayResult | null>(null)

const editingData = ref({
  name: '',
  request_method: 'GET',
  request_url: '',
  request_headers: '',
  request_body: ''
})

const methodOptions = [
  { label: 'GET', value: 'GET' },
  { label: 'POST', value: 'POST' },
  { label: 'PUT', value: 'PUT' },
  { label: 'DELETE', value: 'DELETE' },
  { label: 'PATCH', value: 'PATCH' },
  { label: 'HEAD', value: 'HEAD' },
  { label: 'OPTIONS', value: 'OPTIONS' }
]

// 计算属性
const requests = computed(() => requestStore.savedRequests)

// 表格列定义
const columns = computed<DataTableColumns<HttpRequest>>(() => [
  {
    type: 'selection'
  },
  {
    title: '名称',
    key: 'name',
    width: 150,
    ellipsis: {
      tooltip: true
    }
  },
  {
    title: '方法',
    key: 'request_method',
    width: 80,
    render: (row: HttpRequest) => {
      const colors: Record<string, any> = {
        GET: 'success',
        POST: 'info',
        PUT: 'warning',
        DELETE: 'error'
      }
      return h(NTag, {
        type: colors[row.request_method] || 'default',
        size: 'small',
        bordered: false
      }, { default: () => row.request_method })
    }
  },
  {
    title: 'URL',
    key: 'request_url',
    ellipsis: {
      tooltip: true
    }
  },
  {
    title: '状态',
    key: 'response_status',
    width: 80,
    render: (row: HttpRequest) => {
      if (!row.response_status) return '-'
      const type = row.response_status >= 400 ? 'error' : row.response_status >= 300 ? 'warning' : 'success'
      return h(NTag, { type, size: 'small' }, { default: () => row.response_status })
    }
  },
  {
    title: '耗时',
    key: 'duration',
    width: 100,
    render: (row: HttpRequest) => {
      return row.duration ? formatDuration(row.duration) : '-'
    }
  },
  {
    title: '保存时间',
    key: 'created_at',
    width: 160,
    render: (row: HttpRequest) => {
      return row.created_at ? formatTime(row.created_at) : '-'
    }
  },
  {
    title: '操作',
    key: 'actions',
    width: 180,
    fixed: 'right',
    render: (row: HttpRequest) => {
      return h(NSpace, { size: 'small' }, {
        default: () => [
          h(NButton, {
            size: 'small',
            type: 'primary',
            onClick: () => viewRequest(row)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(EyeOutline) })
          }),
          h(NButton, {
            size: 'small',
            type: 'info',
            onClick: () => replayRequest(row)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(PlayOutline) })
          }),
          h(NButton, {
            size: 'small',
            type: 'error',
            onClick: () => deleteRequest(row.id)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(TrashOutline) })
          })
        ]
      })
    }
  }
])

const detailModalTitle = computed(() => {
  if (isEditing.value) {
    return `编辑请求 - ${currentDetailRequest.value?.name || ''}`
  }
  return `查看请求 - ${currentDetailRequest.value?.name || ''}`
})

// 生命周期
onMounted(() => {
  loadRequests()
})

// 加载请求
const loadRequests = async () => {
  loading.value = true
  try {
    await requestStore.fetchSavedRequests(true)
    messageApi.success('请求列表加载成功')
  } catch (error) {
    console.error('Failed to load saved requests:', error)
    messageApi.error('加载请求列表失败')
  } finally {
    loading.value = false
  }
}

// 处理选择
const handleCheck = (keys: DataTableRowKey[]) => {
  checkedRequests.value = keys
}

// 清空选择
const clearSelection = () => {
  checkedRequests.value = []
}

// 查看请求详情
const viewRequest = (request: HttpRequest) => {
  currentDetailRequest.value = request
  editingData.value = {
    name: request.name || '',
    request_method: request.request_method || 'GET',
    request_url: request.request_url || '',
    request_headers: typeof request.request_headers === 'string'
      ? request.request_headers
      : JSON.stringify(request.request_headers || {}, null, 2),
    request_body: request.request_body || ''
  }
  isEditing.value = false
  showDetailModal.value = true
}

// 重放请求
const replayRequest = async (request: HttpRequest) => {
  try {
    const result = await requestStore.replayRequest(request.id)
    if (result) {
      currentDetailRequest.value = request
      replayResult.value = result
      showReplayModal.value = true
    }
  } catch (error) {
    console.error('Failed to replay request:', error)
    messageApi.error('请求重放失败')
  }
}

// 处理重放按钮（从详情弹窗）
const handleReplay = async () => {
  if (!currentDetailRequest.value) return
  try {
    const result = await requestStore.replayRequest(currentDetailRequest.value.id)
    if (result) {
      replayResult.value = result
      showReplayModal.value = true
    }
  } catch (error) {
    console.error('Failed to replay request:', error)
    messageApi.error('请求重放失败')
  }
}

// 处理详情弹窗确认
const handleDetailConfirm = () => {
  if (isEditing.value) {
    handleSaveDetail()
  } else {
    showDetailModal.value = false
  }
}

// 处理详情弹窗取消
const handleDetailCancel = () => {
  showDetailModal.value = false
  isEditing.value = false
}

// 保存修改
const handleSaveDetail = async () => {
  if (!currentDetailRequest.value) return
  savingDetail.value = true
  try {
    await requestStore.updateSavedRequest(currentDetailRequest.value.id, {
      name: editingData.value.name,
      request_method: editingData.value.request_method,
      request_url: editingData.value.request_url,
      request_headers: editingData.value.request_headers,
      request_body: editingData.value.request_body
    })
    isEditing.value = false
    showDetailModal.value = false
    loadRequests()
  } catch (error) {
    console.error('Failed to update request:', error)
    messageApi.error('更新请求失败')
  } finally {
    savingDetail.value = false
  }
}

// 删除单个请求
const deleteRequest = async (id: string) => {
  try {
    await requestStore.deleteSavedRequest(id)
    messageApi.success('请求删除成功')
    // 重新加载请求列表以更新显示
    loadRequests()
  } catch (error) {
    console.error('Failed to delete request:', error)
    messageApi.error('删除请求失败')
  }
}

// 删除选中的请求
const deleteSelected = async () => {
  deleting.value = true
  try {
    const count = checkedRequests.value.length
    for (const id of checkedRequests.value) {
      await requestStore.deleteSavedRequest(String(id))
    }
    checkedRequests.value = []
    messageApi.success(`成功删除 ${count} 个请求`)
    // 重新加载请求列表以更新显示
    loadRequests()
  } catch (error) {
    console.error('Failed to delete selected requests:', error)
    messageApi.error('删除选中请求失败')
  } finally {
    deleting.value = false
  }
}

// 格式化JSON
const formatJson = (data: any) => {
  if (!data) return '(空)'
  if (typeof data === 'string') {
    try {
      return JSON.stringify(JSON.parse(data), null, 2)
    } catch {
      return data
    }
  }
  return JSON.stringify(data, null, 2)
}

// 格式化JSON字符串（用于重放对比）
const formatJsonString = (str: string | null | undefined): string => {
  if (!str) return '(空)'
  try {
    const parsed = JSON.parse(str)
    return JSON.stringify(parsed, null, 2)
  } catch {
    return str
  }
}

// 差异片段类型
interface DiffSegment {
  type: 'same' | 'different' | 'added' | 'removed'
  value: string
}

// 计算行级差异
const computeLineDiff = (original: string, replay: string): DiffSegment[] => {
  const origLines = original.split('\n')
  const replayLines = replay.split('\n')
  const result: DiffSegment[] = []

  const maxLen = Math.max(origLines.length, replayLines.length)
  for (let i = 0; i < maxLen; i++) {
    const origLine = origLines[i] ?? ''
    const replayLine = replayLines[i] ?? ''
    if (origLine === replayLine) {
      result.push({ type: 'same', value: origLine })
    } else if (origLine === '') {
      result.push({ type: 'added', value: replayLine })
    } else if (replayLine === '') {
      result.push({ type: 'removed', value: origLine })
    } else {
      result.push({ type: 'different', value: replayLine })
    }
  }
  return result
}

// 格式化并计算差异
const formatAndDiff = (original: string | null | undefined, replay: string | null | undefined) => {
  const origStr = formatJsonString(original)
  const replayStr = formatJsonString(replay)
  return {
    formatted: { original: origStr, replay: replayStr },
    diff: computeLineDiff(origStr, replayStr)
  }
}

// 跳转到抓包页面
const goToCapture = () => {
  router.push('/capture')
}
</script>

<style scoped>
.saved-requests-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.saved-requests-container :deep(.n-card) {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
}

.saved-requests-container :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 16px 16px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.saved-requests-container :deep(.n-card-header__main) {
  color: #ffffff !important;
  font-weight: 600;
}

.saved-requests-container :deep(.n-card__content) {
  padding: 20px;
}

.saved-requests-container :deep(.n-button) {
  color: #ffffff;
}

.saved-requests-container :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
}

.saved-requests-container :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

.batch-actions {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

/* 表格样式 */
.saved-requests-container :deep(.n-data-table-th) {
  background: rgba(255, 255, 255, 0.08) !important;
  color: #ffffff !important;
}

.saved-requests-container :deep(.n-data-table-td) {
  color: rgba(255, 255, 255, 0.9) !important;
}

/* 详情弹窗样式 */
.detail-content {
  padding: 16px 0;
}

.detail-row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  color: rgba(255, 255, 255, 0.9);
}

.detail-label {
  color: rgba(255, 255, 255, 0.7);
  min-width: 80px;
  flex-shrink: 0;
}

.detail-url {
  word-break: break-all;
}

.detail-section {
  margin-bottom: 16px;
}

.detail-section .detail-label {
  display: block;
  margin-bottom: 8px;
}

.detail-code {
  background: rgba(0, 0, 0, 0.3);
  padding: 12px;
  border-radius: 6px;
  color: rgba(255, 255, 255, 0.85);
  font-size: 12px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 200px;
  overflow-y: auto;
}

/* 重放对比样式 */
.replay-compare {
  display: flex;
  gap: 16px;
  height: 500px;
}

.replay-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  overflow: hidden;
}

.replay-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.05);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.9);
}

.replay-panel-content {
  flex: 1;
  padding: 12px;
  margin: 0;
  overflow: auto;
  background: rgba(0, 0, 0, 0.2);
  color: rgba(255, 255, 255, 0.85);
  font-size: 12px;
  white-space: pre-wrap;
  word-break: break-all;
}

.diff-content {
  line-height: 1.6;
}

.diff-same {
  color: rgba(255, 255, 255, 0.7);
}

.diff-added {
  background: rgba(46, 204, 113, 0.3);
  color: #2ecc71;
  display: block;
}

.diff-removed {
  background: rgba(231, 76, 60, 0.3);
  color: #e74c3c;
  text-decoration: line-through;
  display: block;
}

.diff-different {
  background: rgba(241, 196, 15, 0.3);
  color: #f1c40f;
  display: block;
}
</style>
