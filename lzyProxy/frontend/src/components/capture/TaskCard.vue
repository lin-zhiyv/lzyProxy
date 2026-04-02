<template>
  <n-card :title="task.name" hoverable>
    <template #header-extra>
      <n-tag :type="statusType">
        {{ statusLabel }}
      </n-tag>
    </template>

    <div class="task-info">
      <div class="info-item">
        <n-icon size="18">
          <DesktopOutline />
        </n-icon>
        <span class="label">端口：</span>
        <span class="value">{{ task.port }}</span>
      </div>

      <div class="info-item">
        <n-icon size="18">
          <TimeOutline />
        </n-icon>
        <span class="label">创建时间：</span>
        <span class="value">{{ formatTime(task.created_at) }}</span>
      </div>

      <div class="info-item">
        <n-icon size="18">
          <SyncOutline />
        </n-icon>
        <span class="label">更新时间：</span>
        <span class="value">{{ formatTime(task.updated_at) }}</span>
      </div>
    </div>

    <template #action>
      <n-space justify="space-between">
        <n-space>
          <n-button
            v-if="task.status === 'stopped'"
            type="primary"
            size="small"
            @click="handleStart"
            :loading="loading"
          >
            启动
          </n-button>

          <n-button
            v-else-if="task.status === 'running'"
            type="warning"
            size="small"
            @click="handleStop"
            :loading="loading"
          >
            停止
          </n-button>

          <n-button
            size="small"
            @click="handleView"
          >
            查看详情
          </n-button>
        </n-space>

        <n-button
          type="error"
          size="small"
          @click="handleDelete"
          :loading="deleting"
        >
          删除
        </n-button>
      </n-space>
    </template>
  </n-card>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { NCard, NTag, NIcon, NButton, NSpace } from 'naive-ui'
import { DesktopOutline, TimeOutline, SyncOutline } from '@vicons/ionicons5'
import type { CaptureTask } from '@/types'
import { TASK_STATUS_LABELS } from '@/utils/constants'
import { formatTime } from '@/utils/format'

const props = defineProps<{
  task: CaptureTask
}>()

const emit = defineEmits<{
  start: [id: number]
  stop: [id: number]
  delete: [id: number]
}>()

const router = useRouter()
const loading = ref(false)
const deleting = ref(false)

// 状态标签
const statusLabel = computed(() => {
  return TASK_STATUS_LABELS[props.task.status as keyof typeof TASK_STATUS_LABELS]?.label || '未知'
})

const statusType = computed(() => {
  return TASK_STATUS_LABELS[props.task.status as keyof typeof TASK_STATUS_LABELS]?.type || 'default'
})

// 启动任务
const handleStart = async () => {
  loading.value = true
  try {
    emit('start', props.task.id)
  } finally {
    loading.value = false
  }
}

// 停止任务
const handleStop = async () => {
  loading.value = true
  try {
    emit('stop', props.task.id)
  } finally {
    loading.value = false
  }
}

// 删除任务
const handleDelete = async () => {
  deleting.value = true
  try {
    emit('delete', props.task.id)
  } finally {
    deleting.value = false
  }
}

// 查看详情
const handleView = () => {
  router.push(`/task/${props.task.id}`)
}
</script>

<style scoped>
.task-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.info-item .label {
  color: var(--n-text-color-3);
}

.info-item .value {
  color: var(--n-text-color);
  font-weight: 500;
}
</style>