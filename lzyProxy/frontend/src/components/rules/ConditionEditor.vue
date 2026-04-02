<template>
  <div class="condition-editor">
    <n-space vertical>
      <!-- 根节点（总是逻辑节点） -->
      <ConditionNode
        v-model="rootNode"
        :is-root="true"
        @remove="handleRemoveRoot"
      />
    </n-space>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { NSpace } from 'naive-ui'
import ConditionNode from './ConditionNode.vue'
import type { ConditionNode as ConditionNodeType } from '@/types'

const props = defineProps<{
  modelValue: ConditionNodeType
}>()

const emit = defineEmits<{
  'update:modelValue': [value: ConditionNodeType]
}>()

// 默认根节点（single只需要1个子条件）
const defaultRootNode: ConditionNodeType = {
  type: 'logic',
  operator: 'single',
  children: [
    { type: 'condition', field: '', operator: '', value: '' }
  ]
}

// 内部状态
const rootNode = ref<ConditionNodeType>(props.modelValue?.type === 'logic' && props.modelValue?.operator
  ? props.modelValue
  : { ...defaultRootNode })

// 根节点不能删除
const handleRemoveRoot = () => {
  // 根节点不执行删除操作
}

// 监听节点变化，同步到外部
watch(rootNode, (newValue) => {
  emit('update:modelValue', newValue)
}, { deep: true })

// 监听外部值变化
watch(() => props.modelValue, (newValue) => {
  if (newValue?.type === 'logic' && newValue?.operator) {
    rootNode.value = newValue
  } else if (!newValue || (typeof newValue === 'object' && Object.keys(newValue).length === 0)) {
    // 如果外部值为空，转换为默认格式
    rootNode.value = { ...defaultRootNode }
  }
}, { immediate: true, deep: true })
</script>

<style scoped>
.condition-editor {
  width: 100%;
}

.condition-editor :deep(.n-space) {
  width: 100%;
}
</style>
