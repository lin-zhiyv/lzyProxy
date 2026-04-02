<template>
  <div class="action-editor">
    <n-space vertical>
      <div
        v-for="(action, index) in actions"
        :key="index"
        class="action-item"
      >
        <n-space align="center" :size="12">
          <n-select
            v-model:value="action.type"
            :options="ACTION_TYPES"
            placeholder="选择动作"
            style="width: 140px;"
          />

          <!-- set_header / add_header / delete_header -->
          <template v-if="['set_header', 'add_header', 'delete_header'].includes(action.type)">
            <n-select
              v-model:value="action.target"
              :options="TARGET_OPTIONS"
              placeholder="目标"
              style="width: 100px;"
            />
            <n-input
              v-model:value="action.key"
              placeholder="头部名称"
              style="width: 150px;"
            />
            <n-input
              v-if="action.type !== 'delete_header'"
              v-model:value="action.value"
              placeholder="头部值"
              style="flex: 1;"
            />
          </template>

          <!-- delay -->
          <template v-else-if="action.type === 'delay'">
            <n-input-number
              v-model:value="action.milliseconds"
              :min="0"
              :max="60000"
              style="flex: 1;"
            >
              <template #suffix>ms</template>
            </n-input-number>
          </template>

          <!-- set_body / set_status_code -->
          <template v-else-if="['set_body', 'set_status_code'].includes(action.type)">
            <n-select
              v-if="action.type === 'set_status_code'"
              v-model:value="action.target"
              :options="TARGET_OPTIONS"
              placeholder="目标"
              style="width: 100px;"
            />
            <n-input
              v-if="action.type === 'set_body'"
              v-model:value="action.value"
              placeholder="设置请求体内容"
              type="textarea"
              :autosize="{ minRows: 1, maxRows: 3 }"
              style="flex: 1;"
            />
            <n-input-number
              v-else
              v-model:value="action.value"
              :min="100"
              :max="599"
              placeholder="状态码"
              style="flex: 1;"
            />
          </template>

          <!-- replace -->
          <template v-else-if="action.type === 'replace'">
            <n-input
              v-model:value="action.target"
              placeholder="目标 (request/response)"
              style="width: 100px;"
            />
            <n-input
              v-model:value="action.pattern"
              placeholder="原内容"
              style="flex: 1;"
            />
            <n-input
              v-model:value="action.replacement"
              placeholder="替换为"
              style="flex: 1;"
            />
          </template>

          <!-- set_query_param / add_query_param / delete_query_param -->
          <template v-else-if="['set_query_param', 'add_query_param', 'delete_query_param'].includes(action.type)">
            <n-input
              v-model:value="action.key"
              placeholder="参数名"
              style="width: 150px;"
            />
            <n-input
              v-if="action.type !== 'delete_query_param'"
              v-model:value="action.value"
              placeholder="参数值"
              style="flex: 1;"
            />
          </template>

          <!-- block / pass -->
          <template v-else-if="['block', 'pass'].includes(action.type)">
            <n-tag :type="action.type === 'block' ? 'error' : 'success'" size="small">
              {{ action.type === 'block' ? '阻断请求' : '放行请求' }}
            </n-tag>
          </template>

          <n-button
            text
            type="error"
            @click="removeAction(index)"
          >
            <template #icon>
              <n-icon><TrashOutline /></n-icon>
            </template>
          </n-button>
        </n-space>
      </div>

      <n-button
        dashed
        type="info"
        @click="addAction"
      >
        <template #icon>
          <n-icon><AddOutline /></n-icon>
        </template>
        添加动作
      </n-button>
    </n-space>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { NSpace, NSelect, NInput, NInputNumber, NButton, NIcon, NTag } from 'naive-ui'
import { AddOutline, TrashOutline } from '@vicons/ionicons5'
import { ACTION_TYPES } from '@/utils/constants'
import type { ActionNode } from '@/types'

const props = defineProps<{
  modelValue: ActionNode[]
}>()

const emit = defineEmits<{
  'update:modelValue': [value: ActionNode[]]
}>()

// 目标选项
const TARGET_OPTIONS = [
  { value: 'request', label: '请求' },
  { value: 'response', label: '响应' }
]

// 内部动作列表
const actions = ref<ActionNode[]>([])

// 创建默认动作
const createDefaultAction = (): ActionNode => ({
  type: ''
})

// 添加动作
const addAction = () => {
  actions.value.push(createDefaultAction())
}

// 删除动作
const removeAction = (index: number) => {
  actions.value.splice(index, 1)
  updateModelValue()
}

// 更新模型值
const updateModelValue = () => {
  // 过滤掉空动作
  const validActions = actions.value.filter(a => a.type)
  emit('update:modelValue', validActions)
}

// 监听动作变化
watch(actions.value, () => {
  updateModelValue()
}, { deep: true })

// 监听外部值变化
watch(() => props.modelValue, (newValue) => {
  if (Array.isArray(newValue)) {
    actions.value = newValue.length > 0 ? newValue : [createDefaultAction()]
  } else {
    actions.value = [createDefaultAction()]
  }
}, { immediate: true, deep: true })
</script>

<style scoped>
.action-editor {
  width: 100%;
}

.action-item {
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}
</style>
