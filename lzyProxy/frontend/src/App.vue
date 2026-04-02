<template>
  <n-config-provider :theme="theme" :theme-overrides="themeOverrides" :locale="zhCN" :date-locale="dateZhCN">
    <n-loading-bar-provider>
      <n-dialog-provider>
        <n-notification-provider>
          <n-message-provider>
            <Suspense>
              <template #default>
                <!-- Determine if current route needs navbar -->
                <div v-if="showNavbar" class="app-layout">
                  <NavBar />
                  <main class="main-content">
                    <router-view />
                  </main>
                </div>
                <div v-else class="auth-layout">
                  <router-view />
                </div>
              </template>
              <template #fallback>
                <Loading />
              </template>
            </Suspense>
          </n-message-provider>
        </n-notification-provider>
      </n-dialog-provider>
    </n-loading-bar-provider>
  </n-config-provider>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  NConfigProvider,
  NLoadingBarProvider,
  NDialogProvider,
  NNotificationProvider,
  NMessageProvider,
  darkTheme,
  zhCN,
  dateZhCN,
  type GlobalThemeOverrides
} from 'naive-ui'
import NavBar from '@/components/common/NavBar.vue'
import Loading from '@/components/common/Loading.vue'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const authStore = useAuthStore()

// Theme configuration
const isDark = ref(false)
const theme = computed(() => isDark.value ? darkTheme : undefined)

// Routes that should NOT show navbar
const authRoutes = ['/login', '/register']

// Determine if navbar should be shown
const showNavbar = computed(() => {
  // If not on auth route and user is authenticated, show navbar
  if (!authRoutes.includes(route.path) && authStore.isAuthenticated) {
    return true
  }
  return false
})

// Theme overrides for glassmorphism-friendly Naive UI components
const themeOverrides: GlobalThemeOverrides = {
  common: {
    // Primary colors
    primaryColor: '#60a5fa',
    primaryColorHover: '#93c5fd',
    primaryColorPressed: '#3b82f6',
    primaryColorSuppl: '#60a5fa',
    // Border radius
    borderRadius: '12px',
    borderRadiusSmall: '8px',
    // Text colors - CRITICAL for glassmorphism
    textColorBase: '#ffffff',
    textColor1: '#ffffff',
    textColor2: 'rgba(255, 255, 255, 0.82)',
    textColor3: 'rgba(255, 255, 255, 0.65)',
    textColorDisabled: 'rgba(255, 255, 255, 0.38)',
    // Component backgrounds
    cardColor: 'rgba(255, 255, 255, 0.12)',
    modalColor: 'rgba(30, 30, 40, 0.85)',
    bodyColor: 'transparent',
    popoverColor: 'rgba(40, 40, 50, 0.92)',
    tableColor: 'rgba(255, 255, 255, 0.05)',
    inputColor: 'rgba(255, 255, 255, 0.1)',
    actionColor: 'rgba(255, 255, 255, 0.08)',
    // Divider color
    dividerColor: 'rgba(255, 255, 255, 0.12)',
    // Border colors
    borderColor: 'rgba(255, 255, 255, 0.15)',
    // Hover/Active colors
    hoverColor: 'rgba(255, 255, 255, 0.08)',
    pressedColor: 'rgba(255, 255, 255, 0.12)',
    // Placeholder text color
    placeholderColor: 'rgba(255, 255, 255, 0.45)',
    // Icon color
    iconColor: 'rgba(255, 255, 255, 0.75)',
    // Scrollbar colors
    scrollbarColor: 'rgba(255, 255, 255, 0.2)',
    scrollbarColorHover: 'rgba(255, 255, 255, 0.3)',
    // Progress colors
    successColor: '#34d399',
    warningColor: '#fbbf24',
    errorColor: '#f87171',
    infoColor: '#60a5fa'
  },
  Button: {
    borderRadiusMedium: '10px',
    borderRadiusSmall: '8px',
    colorPrimary: 'linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%)',
    colorPrimaryHover: 'linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%)',
    colorPrimaryPressed: 'linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)',
    textColorPrimary: '#ffffff',
    textColorHoverPrimary: '#ffffff',
    textColorPressedPrimary: '#ffffff',
    textColorFocusPrimary: '#ffffff',
    // Secondary button
    colorSecondary: 'rgba(255, 255, 255, 0.1)',
    colorSecondaryHover: 'rgba(255, 255, 255, 0.15)',
    colorSecondaryPressed: 'rgba(255, 255, 255, 0.2)',
    textColor: '#ffffff',
    textColorHover: '#ffffff',
    textColorPressed: '#ffffff',
    textColorFocus: '#ffffff',
    textColorDisabled: 'rgba(255, 255, 255, 0.38)',
    borderColor: 'rgba(255, 255, 255, 0.15)',
    borderColorHover: 'rgba(255, 255, 255, 0.25)',
    borderColorPressed: 'rgba(255, 255, 255, 0.35)'
  },
  Card: {
    borderRadius: '16px',
    color: 'rgba(255, 255, 255, 0.1)',
    borderColor: 'rgba(255, 255, 255, 0.12)',
    colorEmbedded: 'rgba(255, 255, 255, 0.06)',
    textColor: '#ffffff',
    titleTextColor: '#ffffff',
    headerTextColor: '#ffffff',
    footerTextColor: 'rgba(255, 255, 255, 0.75)'
  },
  Input: {
    borderRadius: '10px',
    color: 'rgba(255, 255, 255, 0.1)',
    colorFocus: 'rgba(255, 255, 255, 0.15)',
    colorDisabled: 'rgba(255, 255, 255, 0.05)',
    textColor: '#ffffff',
    textColorDisabled: 'rgba(255, 255, 255, 0.38)',
    placeholderColor: 'rgba(255, 255, 255, 0.45)',
    borderColor: 'rgba(255, 255, 255, 0.15)',
    borderColorFocus: '#60a5fa',
    borderColorHover: 'rgba(255, 255, 255, 0.25)',
    caretColor: '#60a5fa'
  },
  DataTable: {
    borderRadius: '14px',
    thColor: 'rgba(255, 255, 255, 0.1)',
    tdColor: 'rgba(255, 255, 255, 0.03)',
    thColorHover: 'rgba(255, 255, 255, 0.15)',
    tdColorHover: 'rgba(255, 255, 255, 0.06)',
    tdColorStriped: 'rgba(255, 255, 255, 0.05)',
    thTextColor: '#ffffff',
    tdTextColor: 'rgba(255, 255, 255, 0.9)',
    borderColor: 'rgba(255, 255, 255, 0.1)',
    sorterColor: '#60a5fa',
    filterColor: 'rgba(255, 255, 255, 0.08)',
    paginationMargin: '16px 0 0 0'
  },
  Menu: {
    borderColor: 'rgba(255, 255, 255, 0.1)',
    itemColorActive: 'rgba(96, 165, 250, 0.25)',
    itemColorHover: 'rgba(255, 255, 255, 0.08)',
    itemColorPressed: 'rgba(255, 255, 255, 0.12)',
    itemTextColorActive: '#ffffff',
    itemTextColorHover: '#ffffff',
    itemTextColorPressed: '#ffffff',
    itemTextColor: 'rgba(255, 255, 255, 0.85)',
    submenuTextColor: 'rgba(255, 255, 255, 0.75)',
    arrowColor: 'rgba(255, 255, 255, 0.6)',
    groupTextColor: 'rgba(255, 255, 255, 0.5)',
    itemHeight: '44px',
    iconSize: '18px'
  },
  Tag: {
    borderRadius: '8px',
    colorBordered: 'transparent',
    // Default tag (灰色)
    color: 'rgba(148, 163, 184, 0.3)',
    textColor: '#ffffff',
    borderColor: 'rgba(148, 163, 184, 0.4)',
    // Success tag (绿色)
    colorSuccess: 'rgba(52, 211, 153, 0.25)',
    textColorSuccess: '#ffffff',
    borderColorSuccess: 'rgba(52, 211, 153, 0.4)',
    // Info tag (蓝色)
    colorInfo: 'rgba(96, 165, 250, 0.25)',
    textColorInfo: '#ffffff',
    borderColorInfo: 'rgba(96, 165, 250, 0.4)',
    // Warning tag (黄色)
    colorWarning: 'rgba(251, 191, 36, 0.25)',
    textColorWarning: '#ffffff',
    borderColorWarning: 'rgba(251, 191, 36, 0.4)',
    // Error tag (红色)
    colorError: 'rgba(248, 113, 113, 0.25)',
    textColorError: '#ffffff',
    borderColorError: 'rgba(248, 113, 113, 0.4)'
  },
  Switch: {
    railColor: 'rgba(255, 255, 255, 0.25)',
    railColorActive: 'rgba(96, 165, 250, 0.7)',
    handleColor: '#ffffff',
    handleBoxShadow: '0 2px 6px rgba(0, 0, 0, 0.3)',
    railColorHover: 'rgba(255, 255, 255, 0.35)',
    railColorActiveHover: 'rgba(96, 165, 250, 0.85)'
  },
  Slider: {
    fillColor: '#60a5fa',
    fillColorHover: '#93c5fd',
    railColor: 'rgba(255, 255, 255, 0.2)',
    railColorHover: 'rgba(255, 255, 255, 0.3)',
    handleColor: '#ffffff',
    handleBoxShadow: '0 2px 6px rgba(0, 0, 0, 0.3)',
    dotColor: 'rgba(255, 255, 255, 0.4)',
    dotColorActive: '#60a5fa'
  },
  Form: {
    labelTextColor: 'rgba(255, 255, 255, 0.9)',
    asteriskColor: '#f87171'
  },
  Alert: {
    borderRadius: '12px',
    color: 'rgba(255, 255, 255, 0.1)',
    textColor: '#ffffff',
    titleTextColor: '#ffffff',
    contentTextColor: 'rgba(255, 255, 255, 0.85)',
    iconColor: '#ffffff',
    closeIconColor: 'rgba(255, 255, 255, 0.6)'
  },
  Divider: {
    color: 'rgba(255, 255, 255, 0.12)',
    textColor: 'rgba(255, 255, 255, 0.65)'
  },
  Empty: {
    textColor: 'rgba(255, 255, 255, 0.6)',
    iconColor: 'rgba(255, 255, 255, 0.4)'
  },
  Spin: {
    color: '#60a5fa',
    textColor: '#ffffff'
  },
  Skeleton: {
    color: 'rgba(255, 255, 255, 0.1)',
    gradientFromColor: 'rgba(255, 255, 255, 0.08)',
    gradientToColor: 'rgba(255, 255, 255, 0.15)'
  },
  Tooltip: {
    color: 'rgba(40, 40, 50, 0.95)',
    textColor: '#ffffff',
    arrowColor: 'rgba(40, 40, 50, 0.95)'
  },
  Popover: {
    color: 'rgba(40, 40, 50, 0.92)',
    textColor: '#ffffff'
  },
  Dropdown: {
    color: 'rgba(40, 40, 50, 0.92)',
    textColor: '#ffffff',
    optionTextColor: '#ffffff',
    optionColorHover: 'rgba(255, 255, 255, 0.08)',
    optionColorActive: 'rgba(96, 165, 250, 0.2)',
    optionTextColorActive: '#ffffff'
  },
  Tabs: {
    tabTextColorLine: 'rgba(255, 255, 255, 0.65)',
    tabTextColorActiveLine: '#ffffff',
    tabTextColorHoverLine: '#ffffff',
    tabColorSegment: 'rgba(255, 255, 255, 0.08)',
    barColor: '#60a5fa',
    tabBorderColor: 'rgba(255, 255, 255, 0.15)'
  },
  Pagination: {
    buttonColor: 'rgba(255, 255, 255, 0.08)',
    buttonColorHover: 'rgba(255, 255, 255, 0.12)',
    buttonColorActive: 'rgba(96, 165, 250, 0.25)',
    buttonTextColor: '#ffffff',
    buttonTextColorHover: '#ffffff',
    buttonTextColorActive: '#ffffff',
    inputColor: 'rgba(255, 255, 255, 0.08)',
    inputTextColor: '#ffffff',
    jumperTextColor: 'rgba(255, 255, 255, 0.65)'
  },
  Steps: {
    indicatorColor: 'rgba(255, 255, 255, 0.15)',
    indicatorBorderColor: 'rgba(255, 255, 255, 0.2)',
    indicatorColorProcess: 'rgba(96, 165, 250, 0.25)',
    indicatorBorderColorProcess: '#60a5fa',
    indicatorColorFinish: 'rgba(96, 165, 250, 0.25)',
    indicatorBorderColorFinish: '#60a5fa',
    indicatorColorWait: 'rgba(255, 255, 255, 0.1)',
    indicatorBorderColorWait: 'rgba(255, 255, 255, 0.25)',
    textColor: '#ffffff',
    textColorProcess: '#ffffff',
    textColorFinish: '#ffffff',
    textColorWait: 'rgba(255, 255, 255, 0.65)',
    titleTextColor: '#ffffff',
    titleTextColorProcess: '#ffffff',
    titleTextColorFinish: '#ffffff',
    titleTextColorWait: 'rgba(255, 255, 255, 0.65)',
    descriptionTextColor: 'rgba(255, 255, 255, 0.65)',
    descriptionTextColorProcess: 'rgba(255, 255, 255, 0.85)'
  },
  Descriptions: {
    labelTextColor: 'rgba(255, 255, 255, 0.75)',
    spanLabelTextColor: 'rgba(255, 255, 255, 0.75)',
    contentTextColor: 'rgba(255, 255, 255, 0.9)',
    wordBreak: 'break-word'
  },
  Dialog: {
    borderRadius: '16px',
    color: 'rgba(40, 40, 55, 0.95)',
    textColor: '#ffffff',
    titleTextColor: '#ffffff',
    contentTextColor: 'rgba(255, 255, 255, 0.85)',
    actionTextColor: '#ffffff'
  },
  Notification: {
    borderRadius: '12px',
    color: 'rgba(40, 40, 55, 0.95)',
    textColor: '#ffffff',
    titleTextColor: '#ffffff',
    descriptionTextColor: 'rgba(255, 255, 255, 0.8)',
    iconColor: '#ffffff',
    closeIconColor: 'rgba(255, 255, 255, 0.6)',
    clearColor: 'rgba(255, 255, 255, 0.75)'
  },
  Message: {
    borderRadius: '10px',
    color: 'rgba(40, 40, 55, 0.92)',
    textColor: '#ffffff',
    iconColor: '#ffffff',
    closeIconColor: 'rgba(255, 255, 255, 0.6)',
    clearanceColor: 'rgba(255, 255, 255, 0.75)'
  },
  Code: {
    color: '#ffffff',
    backgroundColor: 'rgba(0, 0, 0, 0.35)',
    borderRadius: '8px'
  }
}
</script>

<style>
/* Global resets */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html {
  font-size: 16px;
}

body {
  font-family:
    'PingFang SC',
    'Hiragino Sans GB',
    'Microsoft YaHei',
    'Helvetica Neue',
    Helvetica,
    Arial,
    sans-serif;
  font-size: 14px;
  line-height: 1.6;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  background-attachment: fixed;
  min-height: 100vh;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

#app {
  min-height: 100vh;
}

/* Layout containers */
.app-layout {
  min-height: 100vh;
  background: transparent;
}

.auth-layout {
  min-height: 100vh;
}

.main-content {
  padding-top: var(--navbar-height);
  min-height: 100vh;
}

/* Ensure white text on glass backgrounds */
.n-card,
.n-modal,
.n-dropdown,
.n-popover,
.n-tooltip,
.n-notification,
.n-message,
.n-alert {
  color: #ffffff;
}

/* Override any dark text in glass components */
.n-card__content,
.n-card__content .n-p,
.n-descriptions-item__content {
  color: rgba(255, 255, 255, 0.9);
}

/* DataTable specific overrides for glassmorphism */
.n-data-table {
  background: rgba(255, 255, 255, 0.03) !important;
}

.n-data-table .n-data-table-wrapper {
  background: rgba(255, 255, 255, 0.03) !important;
}

.n-data-table table {
  background: rgba(255, 255, 255, 0.03) !important;
}

.n-data-table thead {
  background: rgba(255, 255, 255, 0.08) !important;
}

.n-data-table tbody {
  background: rgba(255, 255, 255, 0.03) !important;
}

.n-data-table th {
  background: rgba(255, 255, 255, 0.08) !important;
  color: #ffffff !important;
}

.n-data-table td {
  background: rgba(255, 255, 255, 0.03) !important;
  color: rgba(255, 255, 255, 0.9) !important;
}

.n-data-table-tr {
  background: rgba(255, 255, 255, 0.02) !important;
}

.n-data-table-tr:hover {
  background: rgba(255, 255, 255, 0.05) !important;
}

/* Virtual scroll container */
.n-data-table .n-scrollbar-container {
  background: rgba(255, 255, 255, 0.02) !important;
}

/* Descriptions table override */
.n-descriptions-table {
  background: rgba(255, 255, 255, 0.03) !important;
}

.n-descriptions-item {
  background: rgba(255, 255, 255, 0.03) !important;
}

.n-descriptions-item__label {
  background: rgba(255, 255, 255, 0.06) !important;
  color: rgba(255, 255, 255, 0.75) !important;
}

.n-descriptions-item__content {
  background: rgba(255, 255, 255, 0.03) !important;
  color: rgba(255, 255, 255, 0.9) !important;
}
</style>
