<template>
  <div class="dashboard-container">
    <n-h1>仪表盘</n-h1>
    <n-p depth="3">欢迎使用网络抓包工具，这里是您的数据概览</n-p>

    <!-- 统计卡片 -->
    <n-grid :cols="4" :x-gap="16" :y-gap="16" class="stats-grid">
      <n-gi>
        <n-card hoverable>
          <n-statistic label="总任务数" :value="taskStats.total">
            <template #suffix>个</template>
          </n-statistic>
        </n-card>
      </n-gi>
      <n-gi>
        <n-card hoverable>
          <n-statistic label="运行中任务" :value="taskStats.running">
            <template #suffix>个</template>
          </n-statistic>
        </n-card>
      </n-gi>
      <n-gi>
        <n-card hoverable>
          <n-statistic label="今日请求数" :value="requestStats.today">
            <template #suffix>个</template>
          </n-statistic>
        </n-card>
      </n-gi>
      <n-gi>
        <n-card hoverable>
          <n-statistic label="保存的请求" :value="requestStats.saved">
            <template #suffix>个</template>
          </n-statistic>
        </n-card>
      </n-gi>
    </n-grid>

    <!-- 快捷操作 -->
    <n-card title="快捷操作" class="quick-actions-card">
      <n-space>
        <n-button type="primary" @click="goToCapture">
          <template #icon>
            <n-icon>
              <AddOutline />
            </n-icon>
          </template>
          新建抓包任务
        </n-button>
        <n-button @click="goToSavedRequests">
          <template #icon>
            <n-icon>
              <ListOutline />
            </n-icon>
          </template>
          查看保存的请求
        </n-button>
        <n-button @click="goToRules">
          <template #icon>
            <n-icon>
              <SettingsOutline />
            </n-icon>
          </template>
          管理拦截规则
        </n-button>
        <n-button @click="goToWeakNetwork">
          <template #icon>
            <n-icon>
              <SpeedometerOutline />
            </n-icon>
          </template>
          弱网配置
        </n-button>
      </n-space>
    </n-card>

    <!-- 最近任务 -->
    <n-card title="最近任务" class="recent-tasks-card">
      <n-data-table
        :columns="taskColumns"
        :data="recentTasks"
        :loading="loading"
        :row-key="(row: any) => row.id"
      />
    </n-card>

    <!-- 最近请求 -->
    <n-card title="最近请求" class="recent-requests-card">
      <n-data-table
        :columns="requestColumns"
        :data="recentRequests"
        :loading="loading"
        :row-key="(row: any) => row.id"
        :max-height="300"
        virtual-scroll
      />
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, h } from 'vue'
import { useRouter } from 'vue-router'
import { useTaskStore } from '@/stores/tasks'
import { useRequestStore } from '@/stores/requests'
import {
  NCard,
  NH1,
  NP,
  NGrid,
  NGi,
  NStatistic,
  NButton,
  NIcon,
  NSpace,
  NDataTable,
  NTag,
  useMessage,
  type DataTableColumns
} from 'naive-ui'
import {
  AddOutline,
  ListOutline,
  SettingsOutline,
  SpeedometerOutline
} from '@vicons/ionicons5'
import type { CaptureTask, HttpRequest } from '@/types'
import { formatTime } from '@/utils/format'

const router = useRouter()
const taskStore = useTaskStore()
const requestStore = useRequestStore()
const messageApi = useMessage()

const loading = ref(false)

// 任务统计
const taskStats = computed(() => {
  const total = taskStore.tasks.length
  const running = taskStore.runningTasks.length
  return { total, running }
})

// 请求统计
const requestStats = computed(() => {
  const today = requestStore.realtimeRequests.length // 简化：使用实时请求数
  const saved = requestStore.savedRequests.length
  return { today, saved }
})

// 最近任务（最多5个）
const recentTasks = computed(() => {
  return taskStore.tasks
    .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
    .slice(0, 5)
})

// 最近请求（最多10个）
const recentRequests = computed(() => {
  return requestStore.realtimeRequests
    .slice(0, 10)
})

// 任务表格列
const taskColumns: DataTableColumns<CaptureTask> = [
  {
    title: '任务名称',
    key: 'name',
    ellipsis: true
  },
  {
    title: '端口',
    key: 'port',
    width: 80
  },
  {
    title: '状态',
    key: 'status',
    width: 100,
    render: (row) => {
      const statusMap: Record<string, any> = {
        running: { type: 'success', label: '运行中' },
        stopped: { type: 'default', label: '已停止' },
        error: { type: 'error', label: '错误' }
      }
      const status = statusMap[row.status] || { type: 'default', label: '未知' }
      return h(NTag, { type: status.type, size: 'small' }, { default: () => status.label })
    }
  },
  {
    title: '更新时间',
    key: 'updated_at',
    width: 180,
    render: (row) => formatTime(row.updated_at)
  },
  {
    title: '操作',
    key: 'actions',
    width: 120,
    render: (row) => {
      return h(NSpace, {}, {
        default: () => [
          h(NButton, {
            size: 'small',
            onClick: () => viewTaskDetail(row.id)
          }, { default: () => '查看' }),
          h(NButton, {
            size: 'small',
            type: row.status === 'running' ? 'warning' : 'primary',
            onClick: () => toggleTaskStatus(row)
          }, { default: () => row.status === 'running' ? '停止' : '启动' })
        ]
      })
    }
  }
]

// 请求表格列
const requestColumns: DataTableColumns<HttpRequest> = [
  {
    title: '方法',
    key: 'method',
    width: 80,
    render: (row) => {
      const colors: Record<string, any> = {
        GET: 'success',
        POST: 'info',
        PUT: 'warning',
        DELETE: 'error'
      }
      return h(NTag, {
        type: colors[row.method] || 'default',
        size: 'small',
        bordered: false
      }, { default: () => row.method })
    }
  },
  {
    title: 'URL',
    key: 'url',
    ellipsis: true
  },
  {
    title: '状态',
    key: 'response_status',
    width: 80,
    render: (row) => {
      if (!row.response_status) return '-'
      return h(NTag, {
        type: row.response_status >= 400 ? 'error' : row.response_status >= 300 ? 'warning' : 'success',
        size: 'small'
      }, { default: () => row.response_status })
    }
  },
  {
    title: '时间',
    key: 'request_time',
    width: 180,
    render: (row) => formatTime(row.request_time)
  }
]

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    await taskStore.fetchTasks()
    await requestStore.fetchSavedRequests()
    messageApi.success('数据加载成功')
  } catch (error) {
    console.error('Failed to load dashboard data:', error)
    messageApi.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 跳转到抓包页面
const goToCapture = () => {
  router.push('/capture')
}

// 跳转到保存的请求
const goToSavedRequests = () => {
  router.push('/saved-requests')
}

// 跳转到规则管理
const goToRules = () => {
  router.push('/rules')
}

// 跳转到弱网配置
const goToWeakNetwork = () => {
  router.push('/weak-network')
}

// 查看任务详情
const viewTaskDetail = (id: number) => {
  router.push(`/task/${id}`)
}

// 切换任务状态
const toggleTaskStatus = async (task: CaptureTask) => {
  try {
    if (task.status === 'running') {
      await taskStore.stopTask(task.id)
    } else {
      await taskStore.startTask(task.id)
    }
  } catch (error) {
    console.error('Failed to toggle task status:', error)
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.dashboard-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.dashboard-container :deep(h1) {
  color: var(--glass-text-primary);
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 8px;
}

.dashboard-container :deep(.n-p) {
  color: var(--glass-text-secondary);
  font-size: 16px;
}

.stats-grid {
  margin: 24px 0;
}

.stats-grid :deep(.n-gi) {
  padding: 8px;
}

.stats-grid :deep(.n-card) {
  background: var(--glass-surface-light);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border-light);
  border-radius: 16px;
  padding: 8px;
  transition: all 0.3s ease;
}

.stats-grid :deep(.n-card:hover) {
  transform: translateY(-4px);
  box-shadow: var(--glass-shadow-hover);
  border-color: var(--glass-border-light);
}

.stats-grid :deep(.n-statistic .n-statistic-value) {
  color: var(--glass-text-primary);
  font-weight: 700;
  font-size: 28px;
}

.stats-grid :deep(.n-statistic .n-statistic-label) {
  color: var(--glass-text-secondary);
  font-size: 14px;
}

.quick-actions-card,
.recent-tasks-card,
.recent-requests-card {
  background: var(--glass-surface-light);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--glass-border-light);
  border-radius: 16px;
  margin: 24px 0;
}

.quick-actions-card :deep(.n-card-header),
.recent-tasks-card :deep(.n-card-header),
.recent-requests-card :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 16px 16px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.quick-actions-card :deep(.n-card-header__main),
.recent-tasks-card :deep(.n-card-header__main),
.recent-requests-card :deep(.n-card-header__main) {
  color: var(--glass-text-primary);
  font-weight: 600;
}

.quick-actions-card :deep(.n-card__content),
.recent-tasks-card :deep(.n-card__content),
.recent-requests-card :deep(.n-card__content) {
  padding: 20px;
}

.quick-actions-card :deep(.n-button) {
  background: var(--glass-surface-medium);
  border: 1px solid var(--glass-border-medium);
  color: var(--glass-text-primary);
  transition: all 0.3s ease;
}

.quick-actions-card :deep(.n-button:hover) {
  background: var(--glass-surface-light);
  border-color: var(--glass-accent);
}

.quick-actions-card :deep(.n-button) {
  color: #ffffff;
}

.quick-actions-card :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
}

.quick-actions-card :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

.recent-tasks-card :deep(.n-data-table),
.recent-requests-card :deep(.n-data-table) {
  background: transparent;
}

/* Ensure data table text is visible */
.recent-tasks-card :deep(.n-data-table-th),
.recent-requests-card :deep(.n-data-table-th) {
  background: rgba(255, 255, 255, 0.08) !important;
  color: #ffffff !important;
}

.recent-tasks-card :deep(.n-data-table-td),
.recent-requests-card :deep(.n-data-table-td) {
  color: rgba(255, 255, 255, 0.9) !important;
}

/* Ensure pagination text is visible */
.recent-tasks-card :deep(.n-pagination),
.recent-requests-card :deep(.n-pagination) {
  color: #ffffff;
}

/* 统计卡片样式 */
.stats-grid :deep(.n-card) {
  background: rgba(255, 255, 255, 0.1);
}

.stats-grid :deep(.n-statistic .n-statistic-value) {
  color: #ffffff !important;
}

.stats-grid :deep(.n-statistic .n-statistic-label) {
  color: rgba(255, 255, 255, 0.8) !important;
}
</style>