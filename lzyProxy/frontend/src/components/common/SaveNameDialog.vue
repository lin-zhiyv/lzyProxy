<template>
  <n-modal v-model:show="showModal" preset="dialog" title="保存请求" @positive-click="handleConfirm">
    <template #header>
      <div>保存请求</div>
    </template>
    <n-form ref="formRef" :model="formData" :rules="rules">
      <n-form-item label="请求名称" path="name">
        <n-input
          v-model:value="formData.name"
          placeholder="请输入请求名称（必填）"
          @keydown.enter="handleConfirm"
        />
      </n-form-item>
    </n-form>
    <template #action>
      <n-space justify="end">
        <n-button @click="handleCancel">取消</n-button>
        <n-button type="primary" :loading="loading" @click="handleConfirm">确定</n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import {
  NModal,
  NForm,
  NFormItem,
  NInput,
  NButton,
  NSpace,
  type FormInst,
  type FormRules
} from 'naive-ui'

const props = defineProps<{
  show: boolean
}>()

const emit = defineEmits<{
  (e: 'update:show', value: boolean): void
  (e: 'confirm', name: string): void
}>()

const showModal = ref(props.show)
const loading = ref(false)
const formRef = ref<FormInst | null>(null)

const formData = ref({
  name: ''
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入请求名称', trigger: 'blur' },
    { min: 1, max: 255, message: '请求名称长度在1到255个字符之间', trigger: 'blur' }
  ]
}

watch(() => props.show, (val) => {
  showModal.value = val
  if (val) {
    formData.value.name = ''
  }
})

watch(showModal, (val) => {
  emit('update:show', val)
})

const handleConfirm = async () => {
  try {
    await formRef.value?.validate()
    emit('confirm', formData.value.name)
    showModal.value = false
  } catch (error) {
    // 验证失败，不关闭弹窗
  }
}

const handleCancel = () => {
  showModal.value = false
}
</script>
