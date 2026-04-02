<template>
  <div class="condition-node" :class="{ 'is-root': isRoot }">
    <!-- 逻辑节点 -->
    <template v-if="node.type === 'logic'">
      <n-card size="small" :bordered="false">
        <template #header>
          <n-space align="center" :size="12">
            <n-select
              v-model:value="node.operator"
              :options="LOGIC_OPERATORS"
              style="width: 100px;"
              @update:value="handleOperatorChange"
            />
            <n-text depth="3" style="font-size: 12px;">
              {{ node.operator === 'not' ? '单个条件' : node.operator === 'single' ? '单个条件' : `${(node.children || []).length} 个子条件` }}
            </n-text>
          </n-space>
        </template>

        <n-space vertical :size="8">
          <!-- NOT 类型的子节点 -->
          <template v-if="node.operator === 'not'">
            <div v-if="node.child" class="child-wrapper">
              <ConditionNode
                v-model="node.child"
                :is-root="false"
                @remove="handleRemoveChild"
              />
            </div>
            <n-button
              v-else
              size="small"
              dashed
              @click="addNotChild"
            >
              添加条件
            </n-button>
          </template>

          <!-- SINGLE/AND/OR 类型的子节点 -->
          <template v-else>
            <div
              v-for="(child, idx) in node.children"
              :key="idx"
              class="child-wrapper"
            >
              <n-space align="center" :size="8">
                <n-text v-if="node.operator !== 'single'" depth="3" style="font-size: 12px; min-width: 40px;">
                  {{ idx + 1 }}
                </n-text>
                <ConditionNode
                  v-if="node.children && node.children[idx]"
                  v-model="node.children[idx]"
                  :is-root="false"
                  @remove="handleRemoveChildAt(idx)"
                />
              </n-space>
            </div>
            <n-button
              v-if="node.operator !== 'single'"
              size="small"
              dashed
              type="info"
              @click="addChild"
            >
              添加条件
            </n-button>
          </template>
        </n-space>
      </n-card>
    </template>

    <!-- 条件节点 -->
    <template v-else>
      <n-space align="center" :size="8">
        <n-select
          v-model:value="node.field"
          :options="RULE_FIELD_PATHS"
          placeholder="选择字段"
          style="width: 180px;"
          @update:value="handleFieldChange"
        />
        <n-select
          v-model:value="node.operator"
          :options="filteredOperators"
          placeholder="选择操作符"
          style="width: 120px;"
          @update:value="handleOperatorChange"
        />
        <n-input
          v-if="needsValue"
          v-model:value="node.value"
          placeholder="输入值"
          style="flex: 1; min-width: 150px;"
          @update:value="handleValueChange"
        />
        <n-tag v-else-if="node.operator === 'exists' || node.operator === 'not_exists'" type="info" size="small">
          {{ node.operator === 'exists' ? '存在' : '不存在' }}
        </n-tag>
        <n-button
          v-if="!isRoot"
          text
          type="error"
          @click="$emit('remove')"
        >
          <template #icon>
            <n-icon><TrashOutline /></n-icon>
          </template>
        </n-button>
      </n-space>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'
import { NSpace, NSelect, NInput, NButton, NIcon, NText, NCard, NTag } from 'naive-ui'
import { TrashOutline } from '@vicons/ionicons5'
import { RULE_FIELD_PATHS, CONDITION_OPERATORS, LOGIC_OPERATORS } from '@/utils/constants'
import type { ConditionNode as ConditionNodeType } from '@/types'

const props = defineProps<{
  modelValue: ConditionNodeType
  isRoot?: boolean
}>()

const emit = defineEmits<{
  'update:modelValue': [value: ConditionNodeType]
  'remove': []
}>()

// 创建默认条件节点
const createDefaultCondition = (): ConditionNodeType => ({
  type: 'condition',
  field: '',
  operator: '',
  value: ''
})

// 创建默认逻辑节点
const createDefaultLogicNode = (op: 'and' | 'or' = 'and'): ConditionNodeType => ({
  type: 'logic',
  operator: op,
  children: [createDefaultCondition()]
})

// 当前节点（使用计算属性实现双向绑定）
const node = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

// 根据字段类型过滤操作符
const filteredOperators = computed(() => {
  const field = node.value.field
  if (!field) return CONDITION_OPERATORS

  // 数值类字段
  if (field.includes('status_code')) {
    return CONDITION_OPERATORS.filter(op =>
      ['equals', 'not_equals', 'greater_than', 'less_than'].includes(op.value)
    )
  }
  // 存在性检查
  return CONDITION_OPERATORS
})

// 是否需要输入值
const needsValue = computed(() => {
  const op = node.value.operator
  return op && op !== 'exists' && op !== 'not_exists'
})

// 字段变化时，重置操作符和值
const handleFieldChange = (newField: string) => {
  node.value = {
    ...node.value,
    field: newField,
    operator: '',
    value: undefined
  }
}

// 操作符变化时
const handleOperatorChange = () => {
  node.value = { ...node.value }
}

// 值变化时
const handleValueChange = () => {
  node.value = { ...node.value }
}

// 添加 AND/OR 子条件
const addChild = () => {
  if (node.value.type !== 'logic') return
  if (!node.value.children) {
    node.value.children = []
  }
  node.value.children.push(createDefaultCondition())
}

// 添加 NOT 子条件
const addNotChild = () => {
  if (node.value.type !== 'logic' || node.value.operator !== 'not') return
  node.value.child = createDefaultCondition()
}

// 移除指定索引的子条件
const handleRemoveChildAt = (index: number) => {
  if (node.value.type !== 'logic' || !node.value.children) return
  // single 操作符不允许移除最后一个子条件
  if (node.value.operator === 'single' && node.value.children.length <= 1) {
    return
  }
  node.value.children.splice(index, 1)
  // 如果没有子条件了，添加一个默认条件
  if (node.value.children.length === 0) {
    node.value.children.push(createDefaultCondition())
  }
}

// 移除 NOT 子条件
const handleRemoveChild = () => {
  if (node.value.type !== 'logic') return
  if (node.value.operator === 'not') {
    node.value.child = undefined
  }
}
</script>

<style scoped>
.condition-node {
  width: 100%;
}

.condition-node.is-root {
  background: transparent;
}

.condition-node :deep(.n-card) {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.condition-node :deep(.n-card__header) {
  padding: 8px 12px;
  border-bottom: none;
}

.condition-node :deep(.n-card__content) {
  padding: 8px 12px;
}

.child-wrapper {
  padding: 8px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 6px;
}
</style>
