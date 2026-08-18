<template>
  <div class="task-detail">
    <h1>任务详情</h1>
    
    <div v-if="loading" class="loading">加载中...</div>
    
    <div v-else-if="task" class="task-info">
      <div class="card">
        <h2>{{ task.name }}</h2>
        <div class="status-badge" :class="statusClass">{{ task.status }}</div>
        
        <div class="info-row">
          <div class="info-item">
            <span class="label">创建时间:</span>
            <span>{{ formatDate(task.created_at) }}</span>
          </div>
          <div class="info-item">
            <span class="label">开始URL:</span>
            <span>{{ task.start_urls.join(', ') }}</span>
          </div>
          <div class="info-item">
            <span class="label">最大深度:</span>
            <span>{{ task.max_depth }}</span>
          </div>
          <div class="info-item">
            <span class="label">并发数:</span>
            <span>{{ task.concurrency }}</span>
          </div>
        </div>
        
        <div class="actions">
          <button v-if="task.status === '等待中'" @click="startTask" class="btn btn-primary">开始任务</button>
          <button v-if="task.status === '运行中'" @click="stopTask" class="btn btn-danger">停止任务</button>
          <button @click="goBack" class="btn btn-secondary">返回列表</button>
        </div>
      </div>
      
      <div class="stats-section">
        <h3>任务统计</h3>
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-value">{{ task.stats?.pages_crawled || 0 }}</div>
            <div class="stat-label">已爬取页面</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ task.stats?.pages_pending || 0 }}</div>
            <div class="stat-label">待爬取页面</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ task.stats?.data_items || 0 }}</div>
            <div class="stat-label">数据项</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ formatTime(task.stats?.elapsed_time || 0) }}</div>
            <div class="stat-label">运行时间</div>
          </div>
        </div>
      </div>
      
      <div class="log-section">
        <h3>任务日志</h3>
        <div class="log-container">
          <div v-for="(log, index) in logs" :key="index" class="log-entry">
            <span class="log-time">{{ formatTime(log.timestamp) }}</span>
            <span class="log-level" :class="'level-' + log.level.toLowerCase()">{{ log.level }}</span>
            <span class="log-message">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <div v-else class="not-found">
      <h2>任务不存在或已被删除</h2>
      <button @click="goBack" class="btn btn-secondary">返回列表</button>
    </div>
  </div>
</template>

<script>
import { getTaskDetail, startTask, stopTask } from '@/api/tasks'

export default {
  name: 'TaskDetailPage',
  data() {
    return {
      task: null,
      logs: [],
      loading: true,
      taskId: null
    }
  },
  computed: {
    statusClass() {
      const statusMap = {
        '等待中': 'status-waiting',
        '运行中': 'status-running',
        '已完成': 'status-completed',
        '已停止': 'status-stopped',
        '出错': 'status-error'
      }
      return statusMap[this.task?.status] || ''
    }
  },
  created() {
    this.taskId = this.$route.params.id
    this.fetchTaskDetail()
    this.startLogPolling()
  },
  beforeUnmount() {
    this.stopLogPolling()
  },
  methods: {
    async fetchTaskDetail() {
      this.loading = true
      try {
        const response = await getTaskDetail(this.taskId)
        this.task = response.data
        this.logs = response.logs || []
      } catch (error) {
        console.error('获取任务详情失败:', error)
      } finally {
        this.loading = false
      }
    },
    
    startLogPolling() {
      this.logPollingInterval = setInterval(() => {
        if (this.task && this.task.status === '运行中') {
          this.fetchTaskDetail()
        }
      }, 5000)
    },
    
    stopLogPolling() {
      if (this.logPollingInterval) {
        clearInterval(this.logPollingInterval)
      }
    },
    
    async startTask() {
      try {
        await startTask(this.taskId)
        this.fetchTaskDetail()
      } catch (error) {
        console.error('启动任务失败:', error)
      }
    },
    
    async stopTask() {
      try {
        await stopTask(this.taskId)
        this.fetchTaskDetail()
      } catch (error) {
        console.error('停止任务失败:', error)
      }
    },
    
    goBack() {
      this.$router.push('/tasks')
    },
    
    formatDate(timestamp) {
      if (!timestamp) return '-'
      const date = new Date(timestamp * 1000)
      return date.toLocaleString()
    },
    
    formatTime(seconds) {
      if (!seconds) return '0秒'
      const hours = Math.floor(seconds / 3600)
      const minutes = Math.floor((seconds % 3600) / 60)
      const remainingSeconds = Math.floor(seconds % 60)
      
      let result = ''
      if (hours > 0) result += `${hours}小时 `
      if (minutes > 0) result += `${minutes}分钟 `
      if (remainingSeconds > 0 || result === '') result += `${remainingSeconds}秒`
      
      return result.trim()
    }
  }
}
</script>

<style scoped>
.task-detail {
  padding: 20px;
}

.loading {
  text-align: center;
  padding: 40px;
  font-size: 18px;
}

.card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  position: relative;
}

.status-badge {
  position: absolute;
  top: 20px;
  right: 20px;
  padding: 5px 10px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
}

.status-waiting {
  background-color: #f8f9fa;
  color: #6c757d;
}

.status-running {
  background-color: #cce5ff;
  color: #004085;
}

.status-completed {
  background-color: #d4edda;
  color: #155724;
}

.status-stopped {
  background-color: #fff3cd;
  color: #856404;
}

.status-error {
  background-color: #f8d7da;
  color: #721c24;
}

.info-row {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 15px;
  margin: 20px 0;
}

.info-item {
  margin-bottom: 10px;
}

.label {
  font-weight: bold;
  margin-right: 5px;
}

.actions {
  margin-top: 20px;
}

.btn {
  padding: 10px 20px;
  margin-right: 10px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary {
  background-color: #007bff;
  color: white;
}

.btn-danger {
  background-color: #dc3545;
  color: white;
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
}

.stats-section {
  margin-bottom: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 15px;
}

.stat-card {
  background: white;
  border-radius: 8px;
  padding: 15px;
  text-align: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 5px;
}

.stat-label {
  color: #6c757d;
}

.log-section {
  margin-top: 20px;
}

.log-container {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  max-height: 300px;
  overflow-y: auto;
  font-family: monospace;
}

.log-entry {
  margin-bottom: 5px;
  padding: 5px 0;
  border-bottom: 1px solid #e9ecef;
}

.log-time {
  color: #6c757d;
  margin-right: 10px;
}

.log-level {
  display: inline-block;
  width: 60px;
  text-align: center;
  padding: 2px 5px;
  border-radius: 3px;
  margin-right: 10px;
  font-size: 12px;
}

.level-info {
  background-color: #cce5ff;
  color: #004085;
}

.level-warning {
  background-color: #fff3cd;
  color: #856404;
}

.level-error {
  background-color: #f8d7da;
  color: #721c24;
}

.level-debug {
  background-color: #d1ecf1;
  color: #0c5460;
}

.not-found {
  text-align: center;
  padding: 40px;
}
</style>