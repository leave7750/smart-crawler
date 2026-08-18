<template>
  <div class="home-page">
    <h1>智能爬虫系统</h1>
    <p>欢迎使用智能爬虫系统 v2.0.0</p>
    
    <div class="quick-actions">
      <h2>快速开始</h2>
      <button @click="$router.push('/tasks')" class="btn btn-primary">
        创建爬虫任务
      </button>
      <button @click="$router.push('/data')" class="btn btn-secondary">
        查看爬取数据
      </button>
    </div>
    
    <div class="system-info">
      <h2>系统状态</h2>
      <div class="status-grid">
        <div class="status-item">
          <h3>运行中任务</h3>
          <p class="number">{{ runningTasks }}</p>
        </div>
        <div class="status-item">
          <h3>总爬取页面</h3>
          <p class="number">{{ totalPages }}</p>
        </div>
        <div class="status-item">
          <h3>存储数据</h3>
          <p class="number">{{ totalData }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { getSystemStats } from '@/api/index'

export default {
  name: 'HomePage',
  data() {
    return {
      runningTasks: 0,
      totalPages: 0,
      totalData: 0
    }
  },
  async created() {
    await this.loadSystemStats()
  },
  methods: {
    async loadSystemStats() {
      try {
        const stats = await getSystemStats()
        this.runningTasks = stats.running_tasks || 0
        this.totalPages = stats.total_pages || 0
        this.totalData = stats.total_data || 0
      } catch (error) {
        console.error('加载系统状态失败:', error)
      }
    }
  }
}
</script>

<style scoped>
.home-page {
  padding: 20px;
}

.quick-actions {
  margin: 30px 0;
}

.btn {
  padding: 10px 20px;
  margin: 0 10px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary {
  background-color: #007bff;
  color: white;
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-top: 20px;
}

.status-item {
  background-color: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
}

.number {
  font-size: 24px;
  font-weight: bold;
  color: #007bff;
  margin: 10px 0;
}
</style>