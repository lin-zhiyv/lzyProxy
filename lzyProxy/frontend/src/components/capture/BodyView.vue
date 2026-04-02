<template>
  <div class="body-container">
    <!-- 视图切换 -->
    <n-space justify="space-between" align="center" class="view-controls">
      <n-radio-group v-model:value="viewMode" size="small">
        <n-radio-button value="raw">原始数据</n-radio-button>
        <n-radio-button value="pretty">格式化</n-radio-button>
        <n-radio-button value="preview">预览</n-radio-button>
      </n-radio-group>

      <n-space>
        <n-tag type="info" size="small">
          {{ sizeInfo }}
        </n-tag>
        <n-button size="small" @click="copyBody">
          复制
        </n-button>
      </n-space>
    </n-space>

    <!-- 内容显示 -->
    <div class="body-content">
      <!-- 原始数据视图 -->
      <div v-if="viewMode === 'raw'" class="raw-view">
        <pre>{{ body || '(空)' }}</pre>
      </div>

      <!-- 格式化视图 -->
      <div v-else-if="viewMode === 'pretty'" class="pretty-view">
        <pre v-if="isJson">{{ formattedJson }}</pre>
        <pre v-else-if="isHtml">{{ formattedHtml }}</pre>
        <pre v-else>{{ body || '(空)' }}</pre>
      </div>

      <!-- 预览视图 -->
      <div v-else-if="viewMode === 'preview'" class="preview-view">
        <div v-if="isJson">
          <n-data-table
            :columns="jsonColumns"
            :data="jsonData"
            :max-height="400"
            virtual-scroll
            size="small"
          />
        </div>
        <div v-else-if="isHtml" v-html="body"></div>
        <div v-else-if="isImage" class="image-preview">
          <img :src="imageSrc" :alt="'Image preview'" />
        </div>
        <div v-else>
          <pre>{{ body || '(空)' }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { NRadioGroup, NRadioButton, NTag, NButton, NSpace, NDataTable, type DataTableColumns } from 'naive-ui'
import { useClipboard } from '@vueuse/core'

const props = defineProps<{
  body?: string
}>()

const viewMode = ref<'raw' | 'pretty' | 'preview'>('pretty')
const { copy } = useClipboard()

// 大小信息
const sizeInfo = computed(() => {
  if (!props.body) return '0 B'
  const bytes = new Blob([props.body]).size
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(2)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
})

// 检查是否为JSON
const isJson = computed(() => {
  if (!props.body) return false
  try {
    JSON.parse(props.body)
    return true
  } catch {
    return false
  }
})

// 检查是否为HTML
const isHtml = computed(() => {
  if (!props.body) return false
  return /<[a-z][\s\S]*>/i.test(props.body)
})

// 检查是否为图片
const isImage = computed(() => {
  if (!props.body) return false
  // 简单的图片URL检查
  return /\.(jpg|jpeg|png|gif|webp|svg)$/i.test(props.body) || props.body.startsWith('data:image/')
})

// 图片src
const imageSrc = computed(() => {
  if (!props.body) return ''
  if (props.body.startsWith('data:image/')) return props.body
  return props.body
})

// 格式化JSON
const formattedJson = computed(() => {
  if (!props.body || !isJson.value) return props.body
  try {
    return JSON.stringify(JSON.parse(props.body), null, 2)
  } catch {
    return props.body
  }
})

// 格式化HTML（美化缩进）
const formattedHtml = computed(() => {
  if (!props.body || !isHtml.value) return props.body
  try {
    // 简单的 HTML 格式化：添加缩进
    let formatted = props.body
      .replace(/></g, '>\n<')  // 在标签之间换行
      .replace(/>\s*</g, '>\n<')  // 移除多余空白并换行
    // 简单缩进
    let indent = 0
    const lines: string[] = []
    formatted.split('\n').forEach(line => {
      const trimmed = line.trim()
      if (!trimmed) return
      // 闭合标签减少缩进
      if (trimmed.startsWith('</')) {
        indent = Math.max(0, indent - 1)
      }
      lines.push('  '.repeat(indent) + trimmed)
      // 开始标签增加缩进
      if (trimmed.startsWith('<') && !trimmed.startsWith('</') && !trimmed.startsWith('<?') && !trimmed.startsWith('<!') && !trimmed.endsWith('/>') && !trimmed.includes('</')) {
        indent++
      }
    })
    return lines.join('\n')
  } catch {
    return props.body
  }
})

// JSON数据表格列
const jsonColumns = computed<DataTableColumns>(() => {
  if (!isJson.value) return []

  try {
    const parsed = JSON.parse(props.body || '{}')
    if (Array.isArray(parsed) && parsed.length > 0) {
      // 数组：显示索引和值
      return [
        {
          title: '索引',
          key: 'index',
          width: 80
        },
        {
          title: '值',
          key: 'value',
          render: (row: any) => {
            return typeof row.value === 'object'
              ? JSON.stringify(row.value, null, 2)
              : String(row.value)
          }
        }
      ]
    } else if (typeof parsed === 'object') {
      // 对象：显示键值对
      return [
        {
          title: '键',
          key: 'key',
          width: 200
        },
        {
          title: '值',
          key: 'value',
          render: (row: any) => {
            return typeof row.value === 'object'
              ? JSON.stringify(row.value, null, 2)
              : String(row.value)
          }
        }
      ]
    }
  } catch {
    // ignore
  }

  return []
})

// JSON表格数据
const jsonData = computed(() => {
  if (!props.body || !isJson.value) return []

  try {
    const parsed = JSON.parse(props.body)
    if (Array.isArray(parsed)) {
      return parsed.map((item, index) => ({
        index,
        value: item
      }))
    } else if (typeof parsed === 'object') {
      return Object.entries(parsed).map(([key, value]) => ({
        key,
        value
      }))
    }
  } catch {
    // ignore
  }

  return []
})

// 复制内容
const copyBody = () => {
  if (props.body) {
    copy(props.body)
    // 可以添加消息提示
  }
}
</script>

<style scoped>
.body-container {
  width: 100%;
}

.view-controls {
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--n-border-color);
}

.body-content {
  font-family: monospace;
  font-size: 12px;
  line-height: 1.5;
}

.raw-view pre,
.pretty-view pre {
  margin: 0;
  padding: 16px;
  background: var(--n-color-embedded);
  border-radius: 4px;
  overflow: auto;
  max-height: 400px;
}

.pretty-view :deep(*) {
  max-width: 100%;
  overflow: auto;
}

.image-preview {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 16px;
  background: var(--n-color-embedded);
  border-radius: 4px;
  max-height: 400px;
  overflow: auto;
}

.image-preview img {
  max-width: 100%;
  max-height: 400px;
  object-fit: contain;
}
</style>