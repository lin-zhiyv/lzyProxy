<template>
  <div v-if="request" class="request-detail">
    <n-tabs type="line" animated>
      <!-- Request 标签页 -->
      <n-tab-pane name="request" tab="Request">
        <div class="tab-content">
          <!-- 概览 -->
          <div class="section">
            <div class="section-title">概览</div>
            <div class="overview-grid">
              <div class="overview-item">
                <div class="label">方法</div>
                <div class="value">
                  <n-tag :type="methodColor">
                    {{ request.method }}
                  </n-tag>
                </div>
              </div>

              <div class="overview-item">
                <div class="label">URL</div>
                <div class="value url">{{ request.url }}</div>
              </div>

              <div class="overview-item">
                <div class="label">请求时间</div>
                <div class="value">{{ formatTime(request.request_time) }}</div>
              </div>

              <div class="overview-item full-width">
                <div class="label">Host</div>
                <div class="value">{{ request.host }}</div>
              </div>

              <div class="overview-item full-width">
                <div class="label">Path</div>
                <div class="value">{{ request.path }}</div>
              </div>

              <div class="overview-item full-width" v-if="request.query_string">
                <div class="label">Query String</div>
                <div class="value code">{{ request.query_string }}</div>
              </div>
            </div>
          </div>

          <!-- 请求头 -->
          <div class="section" v-if="request.request_headers && Object.keys(request.request_headers).length > 0">
            <div class="section-title">请求头</div>
            <HeadersView :headers="request.request_headers" />
          </div>

          <!-- 请求体 -->
          <div class="section" v-if="request.request_body">
            <div class="section-title">请求体</div>
            <BodyView :body="request.request_body" />
          </div>
        </div>
      </n-tab-pane>

      <!-- Response 标签页 -->
      <n-tab-pane name="response" tab="Response">
        <div class="tab-content">
          <!-- 概览 -->
          <div class="section">
            <div class="section-title">概览</div>
            <div class="overview-grid">
              <div class="overview-item">
                <div class="label">状态码</div>
                <div class="value">
                  <n-tag v-if="request.response_status" :type="statusColor">
                    {{ request.response_status }}
                  </n-tag>
                  <span v-else>-</span>
                </div>
              </div>

              <div class="overview-item">
                <div class="label">耗时</div>
                <div class="value">
                  {{ request.duration ? formatDuration(request.duration) : '-' }}
                </div>
              </div>

              <div class="overview-item">
                <div class="label">响应时间</div>
                <div class="value">
                  {{ request.response_time ? formatTime(request.response_time) : '-' }}
                </div>
              </div>
            </div>
          </div>

          <!-- 响应头 -->
          <div class="section" v-if="request.response_headers && Object.keys(request.response_headers).length > 0">
            <div class="section-title">响应头</div>
            <HeadersView :headers="request.response_headers" />
          </div>

          <!-- 响应体 -->
          <div class="section" v-if="request.response_body">
            <div class="section-title">响应体</div>
            <BodyView :body="request.response_body" />
          </div>
        </div>
      </n-tab-pane>

      <!-- 原始数据标签页 -->
      <n-tab-pane name="raw" tab="原始数据">
        <pre class="raw-data">{{ JSON.stringify(request, null, 2) }}</pre>
      </n-tab-pane>
    </n-tabs>
  </div>

  <n-empty v-else description="请选择一个请求以查看详情" size="large">
    <template #icon>
      <n-icon>
        <DocumentOutline />
      </n-icon>
    </template>
  </n-empty>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { NTabs, NTabPane, NTag, NEmpty, NIcon } from 'naive-ui'
import { DocumentOutline } from '@vicons/ionicons5'
import type { HttpRequest } from '@/types'
import { formatTime, formatDuration } from '@/utils/format'
import HeadersView from './HeadersView.vue'
import BodyView from './BodyView.vue'

const props = defineProps<{
  request: HttpRequest | null
}>()

// 方法颜色
const methodColor = computed(() => {
  const colors: Record<string, any> = {
    GET: 'success',
    POST: 'info',
    PUT: 'warning',
    DELETE: 'error',
    PATCH: 'warning',
    HEAD: 'default',
    OPTIONS: 'default'
  }
  return colors[props.request?.method || 'GET'] || 'default'
})

// 状态码颜色
const statusColor = computed(() => {
  if (!props.request?.response_status) return 'default'

  const statusClass = Math.floor(props.request.response_status / 100)
  if (statusClass === 2) return 'success'
  if (statusClass === 3) return 'warning'
  if (statusClass === 4 || statusClass === 5) return 'error'
  return 'default'
})
</script>

<style scoped>
.request-detail {
  height: 100%;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.tab-content {
  max-height: none;
  overflow-y: auto;
  padding-right: 8px;
}

.section {
  margin-bottom: 24px;
}

.section:last-child {
  margin-bottom: 0;
}

.section-title {
  font-size: 12px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.6);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.overview-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.overview-item.full-width {
  grid-column: 1 / -1;
}

.overview-item .label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

.overview-item .value {
  font-size: 14px;
  font-weight: 500;
  word-break: break-all;
  color: rgba(255, 255, 255, 0.9);
}

.overview-item .value.url {
  font-family: monospace;
  font-size: 13px;
}

.overview-item .value.code {
  font-family: monospace;
  font-size: 12px;
  background: rgba(0, 0, 0, 0.3);
  padding: 8px;
  border-radius: 4px;
  white-space: pre-wrap;
  word-break: break-all;
}

.raw-data {
  font-family: monospace;
  font-size: 12px;
  background: rgba(0, 0, 0, 0.3);
  padding: 16px;
  border-radius: 4px;
  overflow: auto;
  max-height: 500px;
  margin: 0;
  color: rgba(255, 255, 255, 0.9);
}

/* 标签页样式 */
:deep(.n-tabs-nav) {
  color: rgba(255, 255, 255, 0.7);
}

:deep(.n-tab) {
  color: rgba(255, 255, 255, 0.7);
}

:deep(.n-tab--active) {
  color: #60a5fa;
}

:deep(.n-tabs-bar) {
  background: #60a5fa;
}
</style>
