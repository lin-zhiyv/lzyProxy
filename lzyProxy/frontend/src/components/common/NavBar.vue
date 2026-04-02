<template>
  <nav class="navbar">
    <!-- Logo / Brand -->
    <router-link to="/dashboard" class="navbar-brand">
      <n-icon :size="28" class="navbar-logo">
        <GlobeOutline />
      </n-icon>
      <span>网络抓包工具</span>
    </router-link>

    <!-- Navigation Links -->
    <div class="navbar-links">
      <router-link
        v-for="link in navLinks"
        :key="link.path"
        :to="link.path"
        class="navbar-link"
        :class="{ active: isActive(link.path) }"
      >
        <n-icon :size="18" style="margin-right: 6px;">
          <component :is="link.icon" />
        </n-icon>
        {{ link.label }}
      </router-link>
    </div>

    <!-- User Section -->
    <div class="navbar-user">
      <!-- Theme Toggle -->
      <n-switch v-model:value="darkMode" size="medium">
        <template #checked>
          <n-icon :size="16"><MoonOutline /></n-icon>
        </template>
        <template #unchecked>
          <n-icon :size="16"><SunnyOutline /></n-icon>
        </template>
      </n-switch>

      <!-- User Dropdown -->
      <template v-if="authStore.isAuthenticated">
        <n-dropdown :options="userOptions" @select="handleUserSelect">
          <n-button text class="user-button">
            <n-avatar round size="small" class="user-avatar">
              {{ userInitials }}
            </n-avatar>
            <span class="username">{{ authStore.user?.username }}</span>
            <n-icon :size="16"><ChevronDownOutline /></n-icon>
          </n-button>
        </n-dropdown>
      </template>

      <!-- Auth Buttons -->
      <template v-else>
        <n-button text @click="goToLogin" class="auth-button">
          登录
        </n-button>
        <n-button type="primary" @click="goToRegister" class="auth-button">
          注册
        </n-button>
      </template>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { ref, computed, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  NIcon,
  NButton,
  NAvatar,
  NSwitch,
  NDropdown,
  type DropdownOption
} from 'naive-ui'
import {
  GlobeOutline,
  HomeOutline,
  SaveOutline,
  CodeWorkingOutline,
  SpeedometerOutline,
  MoonOutline,
  SunnyOutline,
  PersonOutline,
  LogOutOutline,
  ChevronDownOutline
} from '@vicons/ionicons5'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const darkMode = ref(false)

// Navigation links configuration
const navLinks = [
  { path: '/dashboard', label: '仪表盘', icon: HomeOutline },
  { path: '/capture', label: '抓包', icon: GlobeOutline },
  { path: '/saved-requests', label: '已存请求', icon: SaveOutline },
  { path: '/rules', label: '拦截规则', icon: CodeWorkingOutline },
  { path: '/weak-network', label: '弱网配置', icon: SpeedometerOutline }
]

// Check if a link is active
const isActive = (path: string) => {
  return route.path === path || route.path.startsWith(path + '/')
}

// User avatar initials
const userInitials = computed(() => {
  const username = authStore.user?.username || ''
  return username.substring(0, 2).toUpperCase()
})

// User dropdown options
const userOptions = computed<DropdownOption[]>(() => [
  {
    label: '个人中心',
    key: 'profile',
    icon: () => h(NIcon, null, { default: () => h(PersonOutline) })
  },
  {
    type: 'divider',
    key: 'd1'
  },
  {
    label: '退出登录',
    key: 'logout',
    icon: () => h(NIcon, null, { default: () => h(LogOutOutline) })
  }
])

// Handle user dropdown selection
const handleUserSelect = (key: string) => {
  switch (key) {
    case 'profile':
      break
    case 'logout':
      authStore.logout()
      router.push('/login')
      break
  }
}

// Navigation functions
const goToLogin = () => router.push('/login')
const goToRegister = () => router.push('/register')
</script>

<style scoped>
.navbar {
  padding: 0 32px;
}

.navbar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: var(--glass-text-primary);
}

.navbar-brand:hover {
  color: var(--glass-text-primary);
}

.navbar-logo {
  color: var(--glass-accent);
}

.navbar-links {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: 48px;
}

.navbar-link {
  display: flex;
  align-items: center;
  padding: 10px 16px;
  border-radius: 10px;
  color: var(--glass-text-secondary);
  text-decoration: none;
  font-weight: 500;
  font-size: 14px;
  transition: all 0.3s ease;
}

.navbar-link:hover {
  background: var(--glass-surface-light);
  color: var(--glass-text-primary);
}

.navbar-link.active {
  background: linear-gradient(135deg, rgba(96, 165, 250, 0.3), rgba(96, 165, 250, 0.1));
  color: #ffffff;
  border: 1px solid rgba(96, 165, 250, 0.3);
}

.navbar-user {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-button {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 10px;
  background: var(--glass-surface-medium);
  transition: all 0.3s ease;
}

.user-button:hover {
  background: var(--glass-surface-light);
}

.user-avatar {
  background: linear-gradient(135deg, var(--glass-accent), #a78bfa);
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
}

.username {
  color: var(--glass-text-primary);
  font-weight: 500;
  font-size: 14px;
}

.auth-button {
  color: var(--glass-text-secondary);
  font-weight: 500;
}

.auth-button:hover {
  color: var(--glass-text-primary);
}
</style>
