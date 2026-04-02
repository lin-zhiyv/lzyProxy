<template>
  <div class="request-list">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <n-input
        v-model:value="searchText"
        placeholder="搜索 URL、方法、状态码..."
        clearable
        size="small"
        :debounce="300"
      >
        <template #prefix>
          <n-icon>
            <SearchOutline />
          </n-icon>
        </template>
      </n-input>
      <div class="search-options">
        <n-switch v-model:value="deepSearch" size="small">
          <template #checked>
            深度搜索
          </template>
          <template #unchecked>
            深度搜索
          </template>
        </n-switch>
      </div>
    </div>

    <!-- 域名树 -->
    <div class="tree-container">
      <DomainTree
        :requests="filteredRequests"
        @request-click="handleRequestClick"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import {
  NSwitch,
  NIcon,
  NInput
} from 'naive-ui'
import { SearchOutline } from '@vicons/ionicons5'
import type { HttpRequest } from '@/types'
import DomainTree from './DomainTree.vue'

const props = defineProps<{
  requests: HttpRequest[]
  loading?: boolean
}>()

const emit = defineEmits<{
  clear: []
  'row-click': [request: HttpRequest]
  'save': [request: HttpRequest]
}>()

const searchText = ref('')
const deepSearch = ref(false)

// 判断请求是否匹配搜索词
const matchesSearch = (request: HttpRequest, search: string): boolean => {
  // 搜索基本字段
  if (request.url?.toLowerCase().includes(search)) return true
  if (request.method?.toLowerCase().includes(search)) return true
  if (request.response_status && String(request.response_status).includes(search)) return true
  if (request.path?.toLowerCase().includes(search)) return true
  if (request.host?.toLowerCase().includes(search)) return true

  // 如果开启深度搜索，搜索 headers 和 body
  if (deepSearch.value) {
    // 搜索请求头
    if (request.request_headers) {
      for (const value of Object.values(request.request_headers)) {
        if (value?.toLowerCase().includes(search)) return true
      }
    }
    // 搜索响应头
    if (request.response_headers) {
      for (const value of Object.values(request.response_headers)) {
        if (value?.toLowerCase().includes(search)) return true
      }
    }
    // 搜索请求体
    if (request.request_body?.toLowerCase().includes(search)) return true
    // 搜索响应体
    if (request.response_body?.toLowerCase().includes(search)) return true
  }

  return false
}

// 筛选后的请求
const filteredRequests = computed(() => {
  if (!searchText.value.trim()) {
    return props.requests
  }

  const search = searchText.value.toLowerCase().trim()
  return props.requests.filter(request => matchesSearch(request, search))
})

// 清空请求
const clearRequests = () => {
  searchText.value = ''
  emit('clear')
}

// 处理请求点击
const handleRequestClick = (request: HttpRequest) => {
  emit('row-click', request)
}
</script>

<style scoped>
.request-list {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.search-bar {
  padding: 12px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.search-options {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

.tree-container {
  flex: 1;
  overflow: hidden;
}
</style>
