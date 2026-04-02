import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { CaptureTask, CreateTaskRequest } from '@/types'
import * as taskApi from '@/api/tasks'
import { createDiscreteApi } from 'naive-ui'

const { message } = createDiscreteApi(['message'])

export const useTaskStore = defineStore('tasks', () => {
  const tasks = ref<CaptureTask[]>([])
  const currentTask = ref<CaptureTask | null>(null)
  const isLoading = ref(false)

  // 缓存相关
  const tasksCache = ref<{ data: CaptureTask[]; timestamp: number } | null>(null)
  const CACHE_DURATION = 30 * 1000 // 30秒缓存

  // 获取所有任务
  const fetchTasks = async (force = false) => {
    // 检查缓存
    const now = Date.now()
    if (!force && tasksCache.value && now - tasksCache.value.timestamp < CACHE_DURATION) {
      tasks.value = tasksCache.value.data
      return tasksCache.value.data
    }

    isLoading.value = true
    try {
      const data = await taskApi.getTasks()
      tasks.value = data
      // 更新缓存
      tasksCache.value = { data, timestamp: now }
      return data
    } catch (error: any) {
      message.error(error.message || '获取任务列表失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 获取单个任务
  const fetchTask = async (id: number) => {
    isLoading.value = true
    try {
      const data = await taskApi.getTask(id)
      currentTask.value = data
      return data
    } catch (error: any) {
      message.error(error.message || '获取任务详情失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 创建任务
  const createTask = async (taskData: CreateTaskRequest) => {
    isLoading.value = true
    try {
      const data = await taskApi.createTask(taskData)
      tasks.value.push(data)
      // 清除缓存
      tasksCache.value = null
      message.success('任务创建成功')
      return data
    } catch (error: any) {
      message.error(error.message || '创建任务失败')
      throw error
    } finally {
      isLoading.value = false
    }
  }

  // 启动任务
  const startTask = async (id: number) => {
    try {
      await taskApi.startTask(id)

      // 更新本地状态
      const taskIndex = tasks.value.findIndex(task => task.id === id)
      if (taskIndex !== -1) {
        tasks.value[taskIndex]!.status = 'running'
      }

      if (currentTask.value?.id === id) {
        currentTask.value.status = 'running'
      }

      // 清除缓存
      tasksCache.value = null
      message.success('任务启动成功')
      return true
    } catch (error: any) {
      message.error(error.message || '启动任务失败')
      return false
    }
  }

  // 停止任务
  const stopTask = async (id: number) => {
    try {
      await taskApi.stopTask(id)

      // 更新本地状态
      const taskIndex = tasks.value.findIndex(task => task.id === id)
      if (taskIndex !== -1) {
        tasks.value[taskIndex]!.status = 'stopped'
      }

      if (currentTask.value?.id === id) {
        currentTask.value.status = 'stopped'
      }

      // 清除缓存
      tasksCache.value = null
      message.success('任务停止成功')
      return true
    } catch (error: any) {
      message.error(error.message || '停止任务失败')
      return false
    }
  }

  // 删除任务
  const deleteTask = async (id: number) => {
    try {
      await taskApi.deleteTask(id)

      // 从本地状态移除
      tasks.value = tasks.value.filter(task => task.id !== id)

      if (currentTask.value?.id === id) {
        currentTask.value = null
      }

      // 清除缓存
      tasksCache.value = null
      message.success('任务删除成功')
      return true
    } catch (error: any) {
      message.error(error.message || '删除任务失败')
      return false
    }
  }

  // 根据状态筛选任务
  const getTasksByStatus = computed(() => (status: string) => {
    return tasks.value.filter(task => task.status === status)
  })

  // 获取运行中的任务
  const runningTasks = computed(() => {
    return tasks.value.filter(task => task.status === 'running')
  })

  return {
    tasks,
    currentTask,
    isLoading,
    fetchTasks,
    fetchTask,
    createTask,
    startTask,
    stopTask,
    deleteTask,
    getTasksByStatus,
    runningTasks
  }
})