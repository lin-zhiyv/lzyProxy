<template>
  <div class="login-container">
    <n-card class="login-card" title="登录" size="large">
      <n-form
        ref="formRef"
        :model="form"
        :rules="rules"
        @submit.prevent="handleSubmit"
      >
        <n-form-item label="用户名" path="username">
          <n-input
            v-model:value="form.username"
            placeholder="请输入用户名"
            @keydown.enter="handleSubmit"
          />
        </n-form-item>

        <n-form-item label="密码" path="password">
          <n-input
            v-model:value="form.password"
            type="password"
            placeholder="请输入密码"
            show-password-on="click"
            @keydown.enter="handleSubmit"
          />
        </n-form-item>

        <n-form-item>
          <n-button
            type="primary"
            :loading="loading"
            @click="handleSubmit"
            block
          >
            登录
          </n-button>
        </n-form-item>

        <n-form-item>
          <div class="login-footer">
            <span class="footer-text">还没有账号？</span>
            <n-button text type="primary" @click="goToRegister" class="register-link">
              立即注册
            </n-button>
          </div>
        </n-form-item>
      </n-form>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  NCard,
  NForm,
  NFormItem,
  NInput,
  NButton,
  type FormInst,
  type FormRules
} from 'naive-ui'

const router = useRouter()
const authStore = useAuthStore()

const formRef = ref<FormInst | null>(null)
const loading = ref(false)

const form = ref({
  username: '',
  password: ''
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ]
}

// 提交登录
const handleSubmit = async () => {
  try {
    await formRef.value?.validate()
    loading.value = true

    const success = await authStore.login(form.value.username, form.value.password)
    if (success) {
      // 登录成功后跳转到首页
      router.push('/dashboard')
    }
  } catch (error) {
    console.error('Login error:', error)
  } finally {
    loading.value = false
  }
}

// 跳转到注册页
const goToRegister = () => {
  router.push('/register')
}
</script>

<style scoped>
.login-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-card {
  width: 100%;
  max-width: 420px;
  background: rgba(255, 255, 255, 0.18);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 20px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.3);
}

.login-card :deep(.n-card__content) {
  padding: 24px;
}

/* 标题区域 - 增加对比度 */
.login-card :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 20px 20px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 20px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.login-card :deep(.n-card-header__main) {
  color: #ffffff !important;
  font-weight: 600;
  font-size: 20px;
}

/* 表单标签 */
.login-card :deep(.n-form-item-label__text) {
  color: rgba(255, 255, 255, 0.95) !important;
  font-weight: 500;
}

/* 输入框 */
.login-card :deep(.n-input) {
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 255, 255, 0.25);
  color: #ffffff;
}

.login-card :deep(.n-input .n-input__input-el) {
  color: #ffffff;
}

.login-card :deep(.n-input .n-input__placeholder) {
  color: rgba(255, 255, 255, 0.5);
}

.login-card :deep(.n-input:focus) {
  border-color: #60a5fa;
  box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.3);
}

.login-card :deep(.n-input:hover) {
  border-color: rgba(255, 255, 255, 0.4);
}

/* 密码输入框的眼睛图标 */
.login-card :deep(.n-input__eye) {
  color: rgba(255, 255, 255, 0.6);
}

/* 主按钮 */
.login-card :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
  font-weight: 600;
  height: 44px;
  font-size: 16px;
}

.login-card :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

/* 底部链接区域 */
.login-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
}

.footer-text {
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
}

.register-link {
  color: #60a5fa !important;
  font-size: 14px;
  font-weight: 500;
  padding: 0 !important;
  height: auto !important;
}

.register-link:hover {
  color: #93c5fd !important;
}
</style>
