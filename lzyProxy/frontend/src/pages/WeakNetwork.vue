<template>
  <div class="weak-network-container">
    <n-card title="弱网配置" size="small">
      <template #header-extra>
        <n-button type="primary" @click="showCreateModal = true">
          <template #icon>
            <n-icon>
              <AddOutline />
            </n-icon>
          </template>
          新建配置
        </n-button>
      </template>

      <n-data-table
        :columns="columns"
        :data="configs"
        :loading="loading"
        :row-key="(row: any) => row.id"
      >
        <template #empty>
          <n-empty description="暂无弱网配置" size="large">
            <template #icon>
              <n-icon>
                <SpeedometerOutline />
              </n-icon>
            </template>
            <template #extra>
              <n-button type="primary" @click="showCreateModal = true">
                创建第一个配置
              </n-button>
            </template>
          </n-empty>
        </template>
      </n-data-table>
    </n-card>

    <!-- 创建/编辑配置模态框 -->
    <n-modal
      v-model:show="showCreateModal"
      preset="dialog"
      :title="editingConfig ? '编辑配置' : '创建配置'"
    >
      <template #default>
        <n-form ref="configFormRef" :model="configForm" :rules="configRules">
          <n-form-item label="启用配置" path="is_active">
            <n-switch v-model:value="configForm.is_active" />
          </n-form-item>

          <n-divider>网络参数</n-divider>

          <n-form-item label="丢包率" path="loss_rate">
            <n-slider
              v-model:value="configForm.loss_rate"
              :step="1"
              :min="0"
              :max="100"
              :format-tooltip="(value) => `${value}%`"
            />
            <n-input-number
              v-model:value="configForm.loss_rate"
              :min="0"
              :max="100"
              :step="1"
              style="margin-left: 12px; width: 100px;"
            >
              <template #suffix>%</template>
            </n-input-number>
          </n-form-item>

          <n-form-item label="网络延迟" path="delay_ms">
            <n-slider
              v-model:value="configForm.delay_ms"
              :step="10"
              :min="0"
              :max="5000"
              :format-tooltip="(value) => `${value}ms`"
            />
            <n-input-number
              v-model:value="configForm.delay_ms"
              :min="0"
              :max="10000"
              :step="10"
              style="margin-left: 12px; width: 120px;"
            >
              <template #suffix>ms</template>
            </n-input-number>
          </n-form-item>

          <n-grid :cols="2" :x-gap="16">
            <n-gi>
              <n-form-item label="上传带宽" path="upload_speed">
                <n-input-number
                  v-model:value="configForm.upload_speed"
                  :min="0"
                  :max="100000"
                  :step="10"
                  style="width: 100%"
                >
                  <template #suffix>KB/s</template>
                </n-input-number>
              </n-form-item>
            </n-gi>
            <n-gi>
              <n-form-item label="下载带宽" path="download_speed">
                <n-input-number
                  v-model:value="configForm.download_speed"
                  :min="0"
                  :max="100000"
                  :step="10"
                  style="width: 100%"
                >
                  <template #suffix>KB/s</template>
                </n-input-number>
              </n-form-item>
            </n-gi>
          </n-grid>
        </n-form>
      </template>
      <template #action>
        <n-space justify="end">
          <n-button @click="cancelEdit">取消</n-button>
          <n-button type="primary" :loading="saving" @click="saveConfig">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import {
  NCard,
  NButton,
  NIcon,
  NDataTable,
  NEmpty,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NSwitch,
  NDivider,
  NSlider,
  NInputNumber,
  NSpace,
  NTag,
  type FormInst,
  type FormRules
} from 'naive-ui'
import { AddOutline, SpeedometerOutline, EyeOutline, CreateOutline, TrashOutline } from '@vicons/ionicons5'
import type { WeakNetworkConfig, CreateWeakNetworkRequest } from '@/types'

// 这里使用模拟数据，实际应该从API获取
const configs = ref<WeakNetworkConfig[]>([
  {
    id: 1,
    is_active: true,
    loss_rate: 5,
    delay_ms: 200,
    upload_speed: 512,
    download_speed: 1024,
    created_at: '2024-01-01T00:00:00Z'
  },
  {
    id: 2,
    is_active: false,
    loss_rate: 20,
    delay_ms: 1000,
    upload_speed: 128,
    download_speed: 256,
    created_at: '2024-01-02T00:00:00Z'
  }
])

const loading = ref(false)
const showCreateModal = ref(false)
const saving = ref(false)
const editingConfig = ref<WeakNetworkConfig | null>(null)
const configFormRef = ref<FormInst | null>(null)

const configForm = ref<CreateWeakNetworkRequest>({
  is_active: true,
  loss_rate: 0,
  delay_ms: 0,
  upload_speed: 0,
  download_speed: 0
})

const configRules: FormRules = {
  loss_rate: [
    { type: 'number', min: 0, max: 100, message: '丢包率必须在0-100之间', trigger: 'blur' }
  ],
  delay_ms: [
    { type: 'number', min: 0, max: 10000, message: '延迟必须在0-10000ms之间', trigger: 'blur' }
  ],
  upload_speed: [
    { type: 'number', min: 0, max: 100000, message: '上传带宽必须在0-100000KB/s之间', trigger: 'blur' }
  ],
  download_speed: [
    { type: 'number', min: 0, max: 100000, message: '下载带宽必须在0-100000KB/s之间', trigger: 'blur' }
  ]
}

// 表格列定义
const columns = [
  {
    title: '状态',
    key: 'is_active',
    width: 100,
    render: (row: any) => {
      return h(NSwitch, {
        value: row.is_active,
        onUpdateValue: (value) => toggleConfigStatus(row.id, value)
      })
    }
  },
  {
    title: '丢包率',
    key: 'loss_rate',
    width: 100,
    render: (row: any) => {
      return `${row.loss_rate}%`
    }
  },
  {
    title: '延迟',
    key: 'delay_ms',
    width: 100,
    render: (row: any) => {
      return `${row.delay_ms}ms`
    }
  },
  {
    title: '上传带宽',
    key: 'upload_speed',
    width: 120,
    render: (row: any) => {
      return `${row.upload_speed}KB/s`
    }
  },
  {
    title: '下载带宽',
    key: 'download_speed',
    width: 120,
    render: (row: any) => {
      return `${row.download_speed}KB/s`
    }
  },
  {
    title: '创建时间',
    key: 'created_at',
    width: 180
  },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    render: (row: any) => {
      return h(NSpace, { size: 'small' }, {
        default: () => [
          h(NButton, {
            size: 'small',
            type: 'info',
            onClick: () => viewConfig(row)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(EyeOutline) })
          }),
          h(NButton, {
            size: 'small',
            type: 'warning',
            onClick: () => editConfig(row)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(CreateOutline) })
          }),
          h(NButton, {
            size: 'small',
            type: 'error',
            onClick: () => deleteConfig(row.id)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(TrashOutline) })
          })
        ]
      })
    }
  }
]

// 生命周期
onMounted(() => {
  loadConfigs()
})

// 加载配置
const loadConfigs = async () => {
  loading.value = true
  try {
    // TODO: 调用API获取配置
    // configs.value = await getWeakNetworkConfigs()
  } catch (error) {
    console.error('Failed to load configs:', error)
  } finally {
    loading.value = false
  }
}

// 切换配置状态
const toggleConfigStatus = async (id: number, enabled: boolean) => {
  try {
    // TODO: 调用API更新配置状态
    console.log(`Toggle config ${id} to ${enabled}`)
  } catch (error) {
    console.error('Failed to toggle config status:', error)
  }
}

// 查看配置
const viewConfig = (config: WeakNetworkConfig) => {
  console.log('View config:', config)
}

// 编辑配置
const editConfig = (config: WeakNetworkConfig) => {
  editingConfig.value = config
  configForm.value = {
    is_active: config.is_active,
    loss_rate: config.loss_rate,
    delay_ms: config.delay_ms,
    upload_speed: config.upload_speed,
    download_speed: config.download_speed
  }
  showCreateModal.value = true
}

// 删除配置
const deleteConfig = async (id: number) => {
  try {
    // TODO: 调用API删除配置
    console.log('Delete config:', id)
  } catch (error) {
    console.error('Failed to delete config:', error)
  }
}

// 保存配置
const saveConfig = async () => {
  try {
    await configFormRef.value?.validate()
    saving.value = true

    if (editingConfig.value) {
      // TODO: 调用API更新配置
      console.log('Update config:', configForm.value)
    } else {
      // TODO: 调用API创建配置
      console.log('Create config:', configForm.value)
    }

    // 保存成功后关闭模态框并刷新列表
    showCreateModal.value = false
    resetForm()
    loadConfigs()
  } catch (error) {
    console.error('Failed to save config:', error)
  } finally {
    saving.value = false
  }
}

// 取消编辑
const cancelEdit = () => {
  showCreateModal.value = false
  resetForm()
}

// 重置表单
const resetForm = () => {
  configForm.value = {
    is_active: true,
    loss_rate: 0,
    delay_ms: 0,
    upload_speed: 0,
    download_speed: 0
  }
  editingConfig.value = null
}
</script>

<style scoped>
.weak-network-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.weak-network-container :deep(.n-card) {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
}

.weak-network-container :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 16px 16px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.weak-network-container :deep(.n-card-header__main) {
  color: #ffffff !important;
  font-weight: 600;
}

.weak-network-container :deep(.n-card__content) {
  padding: 20px;
}

.weak-network-container :deep(.n-button) {
  color: #ffffff;
}

.weak-network-container :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
}

.weak-network-container :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

/* 表格样式 */
.weak-network-container :deep(.n-data-table-th) {
  background: rgba(255, 255, 255, 0.08) !important;
  color: #ffffff !important;
}

.weak-network-container :deep(.n-data-table-td) {
  color: rgba(255, 255, 255, 0.9) !important;
}

/* 分隔线样式 */
.weak-network-container :deep(.n-divider) {
  color: rgba(255, 255, 255, 0.65);
  border-color: rgba(255, 255, 255, 0.12);
}

/* 输入框样式 */
.weak-network-container :deep(.n-input) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  color: #ffffff;
}

.weak-network-container :deep(.n-input .n-input__input-el) {
  color: #ffffff;
}

.weak-network-container :deep(.n-input .n-input__placeholder) {
  color: rgba(255, 255, 255, 0.45);
}
</style>