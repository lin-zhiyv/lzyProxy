import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// 页面组件（使用懒加载）
const Login = () => import('@/pages/Login.vue')
const Register = () => import('@/pages/Register.vue')
const Dashboard = () => import('@/pages/Dashboard.vue')
const Capture = () => import('@/pages/Capture.vue')
const TaskDetail = () => import('@/pages/TaskDetail.vue')
const SavedRequests = () => import('@/pages/SavedRequests.vue')
const Rules = () => import('@/pages/Rules.vue')
const WeakNetwork = () => import('@/pages/WeakNetwork.vue')

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/dashboard'
    },
    {
      path: '/login',
      name: 'login',
      component: Login,
      meta: { requiresAuth: false }
    },
    {
      path: '/register',
      name: 'register',
      component: Register,
      meta: { requiresAuth: false }
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: Dashboard,
      meta: { requiresAuth: true }
    },
    {
      path: '/capture',
      name: 'capture',
      component: Capture,
      meta: { requiresAuth: true }
    },
    {
      path: '/task/:id',
      name: 'task-detail',
      component: TaskDetail,
      meta: { requiresAuth: true }
    },
    {
      path: '/saved-requests',
      name: 'saved-requests',
      component: SavedRequests,
      meta: { requiresAuth: true }
    },
    {
      path: '/rules',
      name: 'rules',
      component: Rules,
      meta: { requiresAuth: true }
    },
    {
      path: '/weak-network',
      name: 'weak-network',
      component: WeakNetwork,
      meta: { requiresAuth: true }
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/dashboard'
    }
  ]
})

// 路由守卫
router.beforeEach(async (to, from) => {
  const authStore = useAuthStore()

  // 初始化认证状态
  if (!authStore.isAuthenticated) {
    await authStore.init()
  }

  // 检查是否需要认证
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return '/login'
  } else if ((to.path === '/login' || to.path === '/register') && authStore.isAuthenticated) {
    return '/dashboard'
  }
})

export default router