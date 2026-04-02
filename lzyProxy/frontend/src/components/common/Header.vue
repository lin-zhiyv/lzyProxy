<template>
  <div class="header-container">
    <div class="header-left">
      <h1 class="title">网络抓包工具</h1>
      <n-tag type="info" size="small">毕业设计项目</n-tag>
    </div>

    <div class="header-right">
      <n-space align="center" :size="16">
        <!-- 用户信息 -->
        <template v-if="authStore.isAuthenticated">
          <n-dropdown :options="userOptions" @select="handleUserSelect">
            <n-button text>
              <n-avatar round size="small">
                {{ userInitials }}
              </n-avatar>
              <span class="username">{{ authStore.user?.username }}</span>
            </n-button>
          </n-dropdown>
        </template>

        <!-- 登录/注册按钮 -->
        <template v-else>
          <n-button text @click="goToLogin">
            登录
          </n-button>
          <n-button type="primary" @click="goToRegister">
            注册
          </n-button>
        </template>

        <!-- 主题切换 -->
        <n-switch v-model:value="darkMode" size="medium">
          <template #checked>
            <n-icon size="16">
              <MoonOutline />
            </n-icon>
          </template>
          <template #unchecked>
            <n-icon size="16">
              <SunnyOutline />
            </n-icon>
          </template>
        </n-switch>
      </n-space>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { NButton, NAvatar, NTag, NSpace, NSwitch, NIcon, NDropdown, type DropdownOption } from 'naive-ui'
import { MoonOutline, SunnyOutline, PersonOutline, LogOutOutline } from '@vicons/ionicons5'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const darkMode = ref(false)

// 用户头像 initials
const userInitials = computed(() => {
  const username = authStore.user?.username || ''
  return username.substring(0, 2).toUpperCase()
})

// 用户下拉菜单选项
const userOptions = computed<DropdownOption[]>(() => [
  {
    label: '个人中心',
    key: 'profile',
    icon: () => h(NIcon, null, { default: () => h(PersonOutline) })
  },
  {
    label: '退出登录',
    key: 'logout',
    icon: () => h(NIcon, null, { default: () => h(LogOutOutline) })
  }
])

// 处理用户选择
const handleUserSelect = (key: string) => {
  switch (key) {
    case 'profile':
      router.push('/profile')
      break
    case 'logout':
      authStore.logout()
      router.push('/login')
      break
  }
}

// 跳转到登录页
const goToLogin = () => {
  router.push('/login')
}

// 跳转到注册页
const goToRegister = () => {
  router.push('/register')
}
</script>

<style scoped>
.header-container {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
}

.username {
  margin-left: 8px;
  font-weight: 500;
}
</style>