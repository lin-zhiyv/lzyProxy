<template>
  <n-layout has-sider>
    <n-layout-sider
      bordered
      collapse-mode="width"
      :collapsed-width="64"
      :width="240"
      :collapsed="collapsed"
      show-trigger
      @collapse="collapsed = true"
      @expand="collapsed = false"
    >
      <n-menu
        :collapsed="collapsed"
        :collapsed-width="64"
        :collapsed-icon-size="22"
        :options="menuOptions"
        v-model:value="activeKey"
      />
    </n-layout-sider>

    <n-layout>
      <n-layout-header bordered>
        <Header />
      </n-layout-header>

      <n-layout-content content-style="padding: 24px;">
        <router-view />
      </n-layout-content>
    </n-layout>
  </n-layout>
</template>

<script setup lang="ts">
import { ref, watch, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  NLayout,
  NLayoutSider,
  NLayoutHeader,
  NLayoutContent,
  NMenu,
  type MenuOption
} from 'naive-ui'
import {
  HomeOutline as HomeIcon,
  GlobeOutline as GlobeIcon,
  SaveOutline as SaveIcon,
  SettingsOutline as SettingsIcon,
  CodeWorkingOutline as RulesIcon,
  SpeedometerOutline as NetworkIcon
} from '@vicons/ionicons5'
import { useAuthStore } from '@/stores/auth'
import Header from './Header.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const collapsed = ref(false)
const activeKey = ref(route.path)

// 监听路由变化，更新activeKey
watch(() => route.path, (newPath) => {
  activeKey.value = newPath
})

const menuOptions: MenuOption[] = [
  {
    label: '仪表盘',
    key: '/dashboard',
    icon: () => h(HomeIcon)
  },
  {
    label: '抓包任务',
    key: '/capture',
    icon: () => h(GlobeIcon)
  },
  {
    label: '保存的请求',
    key: '/saved-requests',
    icon: () => h(SaveIcon)
  },
  {
    label: '拦截规则',
    key: '/rules',
    icon: () => h(RulesIcon)
  },
  {
    label: '弱网设置',
    key: '/weak-network',
    icon: () => h(NetworkIcon)
  },
  {
    label: '系统设置',
    key: '/settings',
    icon: () => h(SettingsIcon)
  }
]

</script>

<style scoped>
.n-layout-header {
  padding: 0 24px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>