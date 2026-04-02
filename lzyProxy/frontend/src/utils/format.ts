import dayjs from 'dayjs'

// 格式化时间
export const formatTime = (time: string | Date | undefined): string => {
  if (!time) return '-'
  return dayjs(time).format('YYYY-MM-DD HH:mm:ss')
}

// 格式化持续时间（毫秒）
export const formatDuration = (ms: number | undefined): string => {
  if (ms === undefined || ms === null) return '-'
  if (ms < 1000) {
    return `${ms}ms`
  } else if (ms < 60000) {
    return `${(ms / 1000).toFixed(2)}s`
  } else {
    const minutes = Math.floor(ms / 60000)
    const seconds = ((ms % 60000) / 1000).toFixed(1)
    return `${minutes}m ${seconds}s`
  }
}

// 格式化字节大小
export const formatBytes = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`
}

// 格式化HTTP状态码
export const formatStatus = (status?: number): string => {
  if (!status) return '-'

  const statusClass = Math.floor(status / 100)
  let className = ''
  switch (statusClass) {
    case 2:
      className = 'success'
      break
    case 3:
      className = 'warning'
      break
    case 4:
      className = 'error'
      break
    case 5:
      className = 'error'
      break
    default:
      className = 'default'
  }

  return `<span class="status-${className}">${status}</span>`
}

// 截断长文本
export const truncateText = (text: string, maxLength: number = 50): string => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.substring(0, maxLength) + '...'
}

// 美化JSON
export const prettyJson = (obj: any): string => {
  if (!obj) return ''
  try {
    return JSON.stringify(obj, null, 2)
  } catch {
    return String(obj)
  }
}