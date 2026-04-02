<template>
  <div class="rules-container">
    <n-card title="拦截规则" size="small">
      <template #header-extra>
        <n-space :size="12">
          <n-button size="small" @click="showTestModal = true">
            <template #icon>
              <n-icon><PlayOutline /></n-icon>
            </template>
            测试规则
          </n-button>
          <n-button size="small" @click="showImportModal = true">
            <template #icon>
              <n-icon><CloudDownloadOutline /></n-icon>
            </template>
            导入
          </n-button>
          <n-button size="small" @click="handleExport">
            <template #icon>
              <n-icon><CloudUploadOutline /></n-icon>
            </template>
            导出
          </n-button>
          <n-button type="primary" @click="openCreateModal">
            <template #icon>
              <n-icon>
                <AddOutline />
              </n-icon>
            </template>
            新建规则
          </n-button>
        </n-space>
      </template>

      <n-data-table
        :columns="columns"
        :data="ruleStore.rules"
        :loading="ruleStore.isLoading"
        :row-key="(row: any) => row.id"
      >
        <template #empty>
          <n-empty description="暂无拦截规则" size="large">
            <template #icon>
              <n-icon>
                <CodeWorkingOutline />
              </n-icon>
            </template>
            <template #extra>
              <n-button type="primary" @click="openCreateModal">
                创建第一个规则
              </n-button>
            </template>
          </n-empty>
        </template>
      </n-data-table>
    </n-card>

    <!-- 创建/编辑规则模态框 -->
    <n-modal
      v-model:show="showCreateModal"
      preset="dialog"
      :title="editingRule ? '编辑规则' : '创建规则'"
      :show-icon="false"
      style="width: 900px; max-width: 90vw;"
    >
      <template #default>
        <n-form ref="ruleFormRef" :model="ruleForm" :rules="ruleRules">
          <n-form-item label="规则名称" path="name">
            <n-input v-model:value="ruleForm.name" placeholder="请输入规则名称" />
          </n-form-item>

          <n-form-item label="启用规则" path="is_active">
            <n-switch v-model:value="ruleForm.is_active" />
          </n-form-item>

          <n-divider>匹配条件</n-divider>
          <ConditionEditor v-model="ruleForm.conditions" />

          <n-divider>执行动作</n-divider>
          <ActionEditor v-model="ruleForm.actions" />
        </n-form>
      </template>
      <template #action>
        <n-space justify="end">
          <n-button @click="cancelEdit">取消</n-button>
          <n-button type="primary" :loading="saving" @click="saveRule">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 测试规则模态框 -->
    <n-modal
      v-model:show="showTestModal"
      preset="dialog"
      title="测试规则"
      :show-icon="false"
      style="width: 700px; max-width: 90vw;"
    >
      <template #default>
        <n-tabs type="line">
          <n-tab-pane name="request" tab="测试请求">
            <n-form :model="testForm" label-placement="top">
              <n-grid :cols="2" :x-gap="12">
                <n-gi>
                  <n-form-item label="URL">
                    <n-input v-model:value="testForm.url" placeholder="https://example.com/api/test" />
                  </n-form-item>
                </n-gi>
                <n-gi>
                  <n-form-item label="方法">
                    <n-select v-model:value="testForm.method" :options="HTTP_METHODS_OPTIONS" />
                  </n-form-item>
                </n-gi>
              </n-grid>
              <n-form-item label="请求头 (JSON)">
                <n-input
                  v-model:value="testForm.headersJson"
                  type="textarea"
                  placeholder='{"Content-Type": "application/json"}'
                  :autosize="{ minRows: 2, maxRows: 4 }"
                />
              </n-form-item>
              <n-form-item label="请求体">
                <n-input
                  v-model:value="testForm.body"
                  type="textarea"
                  placeholder="请求体内容"
                  :autosize="{ minRows: 2, maxRows: 4 }"
                />
              </n-form-item>
              <n-grid :cols="2" :x-gap="12">
                <n-gi>
                  <n-form-item label="响应状态码">
                    <n-input-number v-model:value="testForm.status_code" :min="100" :max="599" />
                  </n-form-item>
                </n-gi>
              </n-grid>
            </n-form>
          </n-tab-pane>
          <n-tab-pane name="conditions" tab="内联条件">
            <n-form-item label="条件 (JSON)">
              <n-input
                v-model:value="testForm.conditionsJson"
                type="textarea"
                placeholder='{"type": "condition", "field": "request.url", "operator": "contains", "value": "api"}'
                :autosize="{ minRows: 4, maxRows: 8 }"
              />
            </n-form-item>
          </n-tab-pane>
          <n-tab-pane name="actions" tab="内联动作">
            <n-form-item label="动作 (JSON)">
              <n-input
                v-model:value="testForm.actionsJson"
                type="textarea"
                placeholder='[{"type": "delay", "milliseconds": 1000}]'
                :autosize="{ minRows: 4, maxRows: 8 }"
              />
            </n-form-item>
          </n-tab-pane>
        </n-tabs>

        <!-- 测试结果 -->
        <n-divider>测试结果</n-divider>
        <n-space vertical v-if="testResult">
          <n-tag :type="testResult.matched ? 'success' : 'warning'" size="large">
            {{ testResult.matched ? '规则匹配' : '规则不匹配' }}
          </n-tag>
          <n-descriptions v-if="testResult.matched" :column="1" bordered size="small">
            <n-descriptions-item label="匹配动作">
              <n-tag v-for="(action, idx) in testResult.actions" :key="idx" style="margin-right: 8px;">
                {{ action.type }}
              </n-tag>
            </n-descriptions-item>
          </n-descriptions>
          <n-alert v-if="testResult.error" type="error">
            {{ testResult.error }}
          </n-alert>
        </n-space>
      </template>
      <template #action>
        <n-space justify="end">
          <n-button @click="showTestModal = false">关闭</n-button>
          <n-button type="primary" :loading="testing" @click="handleTestRule">执行测试</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 导入规则模态框 -->
    <n-modal
      v-model:show="showImportModal"
      preset="dialog"
      title="导入规则"
      :show-icon="false"
      style="width: 500px;"
    >
      <template #default>
        <n-form :model="importForm" label-placement="top">
          <n-form-item label="规则文件 (JSON)">
            <n-input
              v-model:value="importForm.rulesJson"
              type="textarea"
              placeholder="粘贴导出的规则JSON"
              :autosize="{ minRows: 8, maxRows: 12 }"
            />
          </n-form-item>
          <n-form-item label="选项">
            <n-checkbox v-model:checked="importForm.overwrite">
              覆盖已存在的同名规则
            </n-checkbox>
          </n-form-item>
        </n-form>

        <!-- 导入结果 -->
        <n-divider v-if="importResult">导入结果</n-divider>
        <n-space v-if="importResult">
          <n-tag type="success">成功: {{ importResult.imported }}</n-tag>
          <n-tag type="error">失败: {{ importResult.failed }}</n-tag>
        </n-space>
        <n-ul v-if="importResult && importResult.errors.length > 0" style="margin-top: 12px;">
          <n-li v-for="(err, idx) in importResult.errors.slice(0, 5)" :key="idx" type="error">
            {{ err }}
          </n-li>
        </n-ul>
      </template>
      <template #action>
        <n-space justify="end">
          <n-button @click="showImportModal = false">关闭</n-button>
          <n-button type="primary" :loading="importing" @click="handleImport">导入</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 查看规则详情模态框 -->
    <n-modal
      v-model:show="showViewModal"
      preset="dialog"
      title="规则详情"
      :show-icon="false"
      style="width: 900px; max-width: 90vw;"
    >
      <template #default>
        <n-descriptions label-placement="top" :column="2" bordered size="small">
          <n-descriptions-item label="规则名称">
            {{ viewingRule?.name }}
          </n-descriptions-item>
          <n-descriptions-item label="状态">
            <n-tag :type="viewingRule?.is_active ? 'success' : 'default'" size="small">
              {{ viewingRule?.is_active ? '已启用' : '已禁用' }}
            </n-tag>
          </n-descriptions-item>
          <n-descriptions-item label="创建时间">
            {{ viewingRule?.created_at ? new Date(viewingRule.created_at).toLocaleString('zh-CN') : '-' }}
          </n-descriptions-item>
        </n-descriptions>

        <n-divider>匹配条件</n-divider>
        <pre class="rule-json-preview">{{ formatJson(viewingRule?.conditions) }}</pre>

        <n-divider>执行动作</n-divider>
        <pre class="rule-json-preview">{{ formatJson(viewingRule?.actions) }}</pre>
      </template>
      <template #action>
        <n-space justify="end">
          <n-button @click="showViewModal = false">关闭</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, h, computed } from 'vue'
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
  NSpace,
  NTag,
  NGrid,
  NGi,
  NTabs,
  NTabPane,
  NSelect,
  NInputNumber,
  NAlert,
  NDescriptions,
  NDescriptionsItem,
  NCheckbox,
  NUl,
  NLi,
  useMessage,
  type FormInst,
  type FormRules
} from 'naive-ui'
import {
  AddOutline,
  CodeWorkingOutline,
  EyeOutline,
  CreateOutline,
  TrashOutline,
  PlayOutline,
  CloudDownloadOutline,
  CloudUploadOutline
} from '@vicons/ionicons5'
import ConditionEditor from '@/components/rules/ConditionEditor.vue'
import ActionEditor from '@/components/rules/ActionEditor.vue'
import { useRuleStore } from '@/stores/rules'
import { testRule, importRules, exportRules } from '@/api/rules'
import type { InterceptRule, CreateRuleRequest, ConditionNode, ActionNode, TestResult } from '@/types'

const message = useMessage()
const ruleStore = useRuleStore()

// HTTP方法选项
const HTTP_METHODS_OPTIONS = [
  { value: 'GET', label: 'GET' },
  { value: 'POST', label: 'POST' },
  { value: 'PUT', label: 'PUT' },
  { value: 'DELETE', label: 'DELETE' },
  { value: 'PATCH', label: 'PATCH' },
  { value: 'HEAD', label: 'HEAD' },
  { value: 'OPTIONS', label: 'OPTIONS' }
]

// 默认条件节点
const defaultCondition: ConditionNode = {
  type: 'logic',
  operator: 'single',
  children: [
    { type: 'condition', field: '', operator: '', value: '' }
  ]
}

// 状态
const loading = ref(false)
const showCreateModal = ref(false)
const showTestModal = ref(false)
const showImportModal = ref(false)
const showViewModal = ref(false)
const viewingRule = ref<InterceptRule | null>(null)
const saving = ref(false)
const testing = ref(false)
const importing = ref(false)
const editingRule = ref<InterceptRule | null>(null)
const ruleFormRef = ref<FormInst | null>(null)
const testResult = ref<TestResult | null>(null)
const importResult = ref<{ imported: number; failed: number; errors: any[] } | null>(null)

const ruleForm = ref<CreateRuleRequest>({
  name: '',
  is_active: true,
  conditions: { ...defaultCondition },
  actions: []
})

const testForm = reactive({
  url: 'https://example.com/api/test',
  method: 'GET',
  headersJson: '{}',
  body: '',
  status_code: 200,
  conditionsJson: '',
  actionsJson: ''
})

const importForm = reactive({
  rulesJson: '',
  overwrite: false
})

const ruleRules: FormRules = {
  name: [
    { required: true, message: '请输入规则名称', trigger: 'blur' }
  ]
}

// 表格列定义
const columns = [
  {
    title: '规则名称',
    key: 'name',
    width: 200,
    ellipsis: {
      tooltip: true
    }
  },
  {
    title: '状态',
    key: 'is_active',
    width: 100,
    render: (row: any) => {
      return h(NSwitch, {
        value: row.is_active,
        onUpdateValue: (value: boolean) => handleToggleStatus(row.id, value)
      })
    }
  },
  {
    title: '匹配条件',
    key: 'conditions',
    ellipsis: {
      tooltip: true
    },
    render: (row: any) => {
      return h('pre', { style: 'font-size: 12px; margin: 0; white-space: pre-wrap;' }, JSON.stringify(row.conditions, null, 2))
    }
  },
  {
    title: '执行动作',
    key: 'actions',
    ellipsis: {
      tooltip: true
    },
    render: (row: any) => {
      return h('pre', { style: 'font-size: 12px; margin: 0; white-space: pre-wrap;' }, JSON.stringify(row.actions, null, 2))
    }
  },
  {
    title: '创建时间',
    key: 'created_at',
    width: 180,
    render: (row: any) => {
      return new Date(row.created_at).toLocaleString('zh-CN')
    }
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
            onClick: () => viewRule(row)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(EyeOutline) })
          }),
          h(NButton, {
            size: 'small',
            type: 'warning',
            onClick: () => editRule(row)
          }, {
            default: () => h(NIcon, { size: 14 }, { default: () => h(CreateOutline) })
          }),
          h(NButton, {
            size: 'small',
            type: 'error',
            onClick: () => handleDeleteRule(row.id)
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
  ruleStore.fetchRules()
})

// 打开创建模态框
const openCreateModal = () => {
  editingRule.value = null
  ruleForm.value = {
    name: '',
    is_active: true,
    conditions: { ...defaultCondition },
    actions: []
  }
  showCreateModal.value = true
}

// 切换规则状态
const handleToggleStatus = async (id: number, is_active: boolean) => {
  await ruleStore.toggleRuleStatus(id, is_active)
}

// 查看规则
const viewRule = (rule: InterceptRule) => {
  viewingRule.value = rule
  showViewModal.value = true
}

// 格式化 JSON
const formatJson = (data: any) => {
  if (!data) return '(空)'
  if (typeof data === 'string') {
    try {
      return JSON.stringify(JSON.parse(data), null, 2)
    } catch {
      return data
    }
  }
  return JSON.stringify(data, null, 2)
}

// 编辑规则
const editRule = (rule: InterceptRule) => {
  editingRule.value = rule
  ruleForm.value = {
    name: rule.name,
    is_active: rule.is_active,
    conditions: rule.conditions,
    actions: rule.actions
  }
  showCreateModal.value = true
}

// 删除规则
const handleDeleteRule = async (id: number) => {
  await ruleStore.deleteRule(id)
}

// 保存规则
const saveRule = async () => {
  try {
    await ruleFormRef.value?.validate()
    saving.value = true

    if (editingRule.value) {
      await ruleStore.updateRule(editingRule.value.id, ruleForm.value)
    } else {
      await ruleStore.createRule(ruleForm.value)
    }

    showCreateModal.value = false
    resetForm()
  } catch (error) {
    console.error('Failed to save rule:', error)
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
  ruleForm.value = {
    name: '',
    is_active: true,
    conditions: { ...defaultCondition },
    actions: []
  }
  editingRule.value = null
}

// 测试规则
const handleTestRule = async () => {
  testing.value = true
  testResult.value = null

  try {
    // 解析测试请求
    let headers: Record<string, string> = {}
    try {
      headers = JSON.parse(testForm.headersJson || '{}')
    } catch {
      message.error('请求头JSON格式错误')
      testing.value = false
      return
    }

    // 解析内联条件和动作
    let inlineConditions = null
    let inlineActions: ActionNode[] = []

    if (testForm.conditionsJson) {
      try {
        inlineConditions = JSON.parse(testForm.conditionsJson)
      } catch {
        message.error('条件JSON格式错误')
        testing.value = false
        return
      }
    }

    if (testForm.actionsJson) {
      try {
        inlineActions = JSON.parse(testForm.actionsJson)
      } catch {
        message.error('动作JSON格式错误')
        testing.value = false
        return
      }
    }

    const testRequest = {
      url: testForm.url,
      method: testForm.method,
      headers,
      body: testForm.body || undefined,
      status_code: testForm.status_code
    }

    testResult.value = await testRule(testRequest, undefined, inlineConditions, inlineActions)
  } catch (error: any) {
    message.error(error.message || '测试失败')
  } finally {
    testing.value = false
  }
}

// 导出规则
const handleExport = async () => {
  try {
    const result = await exportRules()
    const json = JSON.stringify(result.rules, null, 2)
    const blob = new Blob([json], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `rules_export_${Date.now()}.json`
    a.click()
    URL.revokeObjectURL(url)
    message.success(`已导出 ${result.count} 条规则`)
  } catch (error: any) {
    message.error(error.message || '导出失败')
  }
}

// 导入规则
const handleImport = async () => {
  importing.value = true
  importResult.value = null

  try {
    let rules
    try {
      rules = JSON.parse(importForm.rulesJson)
    } catch {
      message.error('规则JSON格式错误')
      importing.value = false
      return
    }

    if (!Array.isArray(rules)) {
      message.error('规则必须是数组格式')
      importing.value = false
      return
    }

    importResult.value = await importRules(rules, importForm.overwrite)
    await ruleStore.fetchRules(true)
  } catch (error: any) {
    message.error(error.message || '导入失败')
  } finally {
    importing.value = false
  }
}
</script>

<style scoped>
.rules-container {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.rules-container :deep(.n-card) {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 16px;
}

.rules-container :deep(.n-card-header) {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 16px 16px 0 0;
  margin: -1px -1px 0 -1px;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.rules-container :deep(.n-card-header__main) {
  color: #ffffff !important;
  font-weight: 600;
}

.rules-container :deep(.n-card__content) {
  padding: 20px;
}

/* 按钮样式 */
.rules-container :deep(.n-button) {
  color: #ffffff;
}

.rules-container :deep(.n-button--primary-type) {
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  border: none;
}

.rules-container :deep(.n-button--primary-type:hover) {
  background: linear-gradient(135deg, #93c5fd 0%, #c4b5fd 100%);
}

/* 开关样式 */
.rules-container :deep(.n-switch) {
  opacity: 1;
}

/* 表格样式 */
.rules-container :deep(.n-data-table-th) {
  background: rgba(255, 255, 255, 0.08) !important;
  color: #ffffff !important;
}

.rules-container :deep(.n-data-table-td) {
  color: rgba(255, 255, 255, 0.9) !important;
}

/* 分隔线样式 */
.rules-container :deep(.n-divider) {
  color: rgba(255, 255, 255, 0.65);
  border-color: rgba(255, 255, 255, 0.12);
}

/* 输入框样式 */
.rules-container :deep(.n-input),
.rules-container :deep(.n-input-number) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  color: #ffffff;
}

.rules-container :deep(.n-input .n-input__input-el),
.rules-container :deep(.n-input-number .n-input__input-el) {
  color: #ffffff;
}

.rules-container :deep(.n-input .n-input__placeholder),
.rules-container :deep(.n-input-number .n-input__placeholder) {
  color: rgba(255, 255, 255, 0.45);
}

/* select 下拉样式 */
.rules-container :deep(.n-base-select) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

/* textarea 样式 */
.rules-container :deep(.n-input--textarea) {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
}

/* 标签页样式 */
.rules-container :deep(.n-tabs-nav) {
  color: rgba(255, 255, 255, 0.7);
}

.rules-container :deep(.n-tab) {
  color: rgba(255, 255, 255, 0.7);
}

.rules-container :deep(.n-tab--active) {
  color: #60a5fa;
}

/* form item 样式 */
.rules-container :deep(.n-form-item) {
  color: rgba(255, 255, 255, 0.9);
}

.rules-container :deep(.n-form-item-label) {
  color: rgba(255, 255, 255, 0.7);
}

/* 规则 JSON 预览 */
.rule-json-preview {
  background: rgba(0, 0, 0, 0.3);
  padding: 12px;
  border-radius: 6px;
  color: rgba(255, 255, 255, 0.85);
  font-size: 12px;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 250px;
  overflow-y: auto;
}

/* 查看规则详情模态框中的 descriptions 样式 */
.rules-container :deep(.n-descriptions-table) {
  background: rgba(255, 255, 255, 0.05);
}

.rules-container :deep(.n-descriptions-label) {
  background: rgba(0, 0, 0, 0.2) !important;
  color: rgba(255, 255, 255, 0.9) !important;
  font-weight: 600;
}

.rules-container :deep(.n-descriptions-content) {
  background: rgba(255, 255, 255, 0.05);
  color: rgba(255, 255, 255, 0.85);
}

.rules-container :deep(.n-descriptions-th) {
  background: rgba(0, 0, 0, 0.2) !important;
  color: rgba(255, 255, 255, 0.9) !important;
}

.rules-container :deep(.n-descriptions-td) {
  background: rgba(255, 255, 255, 0.05);
  color: rgba(255, 255, 255, 0.85);
}
</style>

<!-- 查看规则详情弹窗样式（不 scoped） -->
<style>
/* 覆盖 modal 内 descriptions 的表头颜色 */
body > div.n-modal-container .n-descriptions-th,
body > div.n-modal-container .n-descriptions-table th {
  background-color: rgba(0, 0, 0, 0.2) !important;
  color: rgba(255, 255, 255, 0.9) !important;
}

body > div.n-modal-container .n-descriptions-td,
body > div.n-modal-container .n-descriptions-table td {
  background-color: rgba(255, 255, 255, 0.05) !important;
  color: rgba(255, 255, 255, 0.85) !important;
}

body > div.n-modal-container .n-descriptions-label {
  background-color: rgba(0, 0, 0, 0.2) !important;
  color: rgba(255, 255, 255, 0.9) !important;
}

body > div.n-modal-container .n-descriptions-content {
  background-color: rgba(255, 255, 255, 0.05) !important;
  color: rgba(255, 255, 255, 0.85) !important;
}
</style>
