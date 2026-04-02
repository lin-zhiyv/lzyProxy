<template>
  <div class="headers-container">
    <n-data-table
      :columns="columns"
      :data="headersData"
      :max-height="400"
      virtual-scroll
      size="small"
      :single-line="false"
    />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { NDataTable, type DataTableColumns } from 'naive-ui'

const props = defineProps<{
  headers: Record<string, string>
}>()

// 转换headers对象为数组
const headersData = computed(() => {
  return Object.entries(props.headers || {}).map(([key, value]) => ({
    key,
    value
  }))
})

// 表格列定义
const columns: DataTableColumns = [
  {
    title: '名称',
    key: 'key',
    width: 200,
    ellipsis: {
      tooltip: true
    },
    render: (row: any) => {
      return row.key
    }
  },
  {
    title: '值',
    key: 'value',
    ellipsis: {
      tooltip: true
    },
    render: (row: any) => {
      return row.value
    }
  }
]
</script>

<style scoped>
.headers-container {
  width: 100%;
}
</style>