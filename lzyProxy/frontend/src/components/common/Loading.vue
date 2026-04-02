<template>
  <div class="loading-container">
    <n-spin :show="show">
      <slot>
        <div class="loading-content">
          <n-icon size="48" :depth="3">
            <GlobeOutline />
          </n-icon>
          <p class="loading-text">{{ text }}</p>
        </div>
      </slot>
    </n-spin>
  </div>
</template>

<script setup lang="ts">
import { NSpin, NIcon } from 'naive-ui'
import { GlobeOutline } from '@vicons/ionicons5'

defineProps({
  show: {
    type: Boolean,
    default: true
  },
  text: {
    type: String,
    default: '加载中...'
  }
})
</script>

<style scoped>
.loading-container {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}

.loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 48px;
}

.loading-text {
  margin: 0;
  font-size: 16px;
  color: var(--n-text-color);
}
</style>