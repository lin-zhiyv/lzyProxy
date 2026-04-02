<template>
  <div class="domain-tree">
    <!-- 域名列表 -->
    <div class="domain-list">
      <div
        v-for="group in domainGroups"
        :key="group.domain"
        class="domain-group"
      >
        <!-- 域名（可展开） -->
        <div
          class="domain-item"
          :class="{ expanded: group.expanded }"
          @click="toggleDomain(group.domain)"
        >
          <n-icon size="16" class="expand-icon">
            <CaretForwardOutline />
          </n-icon>
          <n-icon size="16" class="domain-icon">
            <GlobeOutline />
          </n-icon>
          <span class="domain-name">{{ group.domain }}</span>
          <n-tag size="small" type="info" class="count-tag">
            {{ group.requests.length }}
          </n-tag>
        </div>

        <!-- 请求列表（可折叠） -->
        <div v-show="group.expanded" class="request-list">
          <div
            v-for="request in group.requests"
            :key="request.id"
            class="request-item"
            :class="{ selected: selectedRequestId === request.id }"
            @click="selectRequest(request)"
          >
            <n-icon size="14" class="method-icon">
              <ArrowForwardOutline />
            </n-icon>
            <n-tag :type="getMethodColor(request.method)" size="small" :bordered="false">
              {{ request.method }}
            </n-tag>
            <span class="request-path" :title="request.path">
              {{ formatPath(request.path) }}
            </span>
            <n-tag v-if="request.response_status" :type="getStatusColor(request.response_status)" size="small" class="status-tag">
              {{ request.response_status }}
            </n-tag>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="domainGroups.length === 0" class="empty-state">
        <n-icon size="48" depth="3">
          <GlobeOutline />
        </n-icon>
        <p>暂无请求数据</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { NIcon, NTag } from 'naive-ui'
import { GlobeOutline, CaretForwardOutline, ArrowForwardOutline } from '@vicons/ionicons5'
import type { HttpRequest } from '@/types'

interface DomainGroup {
  domain: string
  expanded: boolean
  requests: HttpRequest[]
}

const props = defineProps<{
  requests: HttpRequest[]
}>()

const emit = defineEmits<{
  'request-click': [request: HttpRequest]
}>()

const selectedRequestId = ref<string | null>(null)

// 跟踪域名展开状态
const expandedDomains = ref<Set<string>>(new Set())

// 按域名分组
const domainGroups = computed<DomainGroup[]>(() => {
  const groups: Record<string, HttpRequest[]> = {}

  // 按域名分组
  for (const request of props.requests) {
    const domain = request.host || 'unknown'
    if (!groups[domain]) {
      groups[domain] = []
    }
    groups[domain]!.push(request)
  }

  // 转换为数组并排序（按域名字母序）
  return Object.keys(groups)
    .sort()
    .map(domain => ({
      domain,
      expanded: expandedDomains.value.has(domain), // 根据展开状态决定
      requests: groups[domain]!
    }))
})

// 切换域名展开/折叠
const toggleDomain = (domain: string) => {
  if (expandedDomains.value.has(domain)) {
    expandedDomains.value.delete(domain)
  } else {
    expandedDomains.value.add(domain)
  }
  // 触发响应式更新
  expandedDomains.value = new Set(expandedDomains.value)
}

// 选择请求
const selectRequest = (request: HttpRequest) => {
  selectedRequestId.value = request.id
  emit('request-click', request)
}

// 格式化路径（截断过长路径）
const formatPath = (path: string | undefined): string => {
  if (!path) return '-'
  if (path.length > 30) {
    return '...' + path.slice(-27)
  }
  return path
}

// 获取方法颜色
const getMethodColor = (method: string | undefined): any => {
  const colors: Record<string, any> = {
    GET: 'success',
    POST: 'info',
    PUT: 'warning',
    DELETE: 'error',
    PATCH: 'warning',
    HEAD: 'default',
    OPTIONS: 'default'
  }
  return colors[method || ''] || 'default'
}

// 获取状态码颜色
const getStatusColor = (status: number): any => {
  const statusClass = Math.floor(status / 100)
  if (statusClass === 2) return 'success'
  if (statusClass === 3) return 'warning'
  if (statusClass === 4 || statusClass === 5) return 'error'
  return 'default'
}
</script>

<style scoped>
.domain-tree {
  height: 100%;
  overflow: hidden;
}

.domain-list {
  height: 100%;
  overflow-y: auto;
}

.domain-group {
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.domain-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  cursor: pointer;
  transition: background-color 0.2s;
  user-select: none;
}

.domain-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.domain-item.expanded {
  background: rgba(255, 255, 255, 0.03);
}

.expand-icon {
  transition: transform 0.2s;
  color: rgba(255, 255, 255, 0.5);
}

.domain-item.expanded .expand-icon {
  transform: rotate(90deg);
}

.domain-icon {
  color: #60a5fa;
}

.domain-name {
  flex: 1;
  font-size: 13px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.9);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.count-tag {
  flex-shrink: 0;
}

.request-list {
  background: rgba(0, 0, 0, 0.2);
}

.request-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px 8px 36px;
  cursor: pointer;
  transition: background-color 0.2s;
  border-left: 2px solid transparent;
}

.request-item:hover {
  background: rgba(255, 255, 255, 0.05);
}

.request-item.selected {
  background: rgba(96, 165, 250, 0.15);
  border-left-color: #60a5fa;
}

.method-icon {
  color: rgba(255, 255, 255, 0.4);
  flex-shrink: 0;
}

.request-path {
  flex: 1;
  font-size: 12px;
  font-family: monospace;
  color: rgba(255, 255, 255, 0.7);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.status-tag {
  flex-shrink: 0;
  font-size: 10px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 0;
  color: rgba(255, 255, 255, 0.4);
}

.empty-state p {
  margin: 8px 0 0 0;
  font-size: 14px;
}
</style>
