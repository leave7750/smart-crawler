<template>
  <div class="task-management">
    <h1>任务管理</h1>
    
    <div class="task-form">
      <h2>创建新任务</h2>
      <form @submit.prevent="createTask">
        <div class="form-group">
          <label>任务名称:</label>
          <input v-model="newTask.name" type="text" required>
        </div>
        
        <div class="form-group">
          <label>起始URLs (每行一个):</label>
          <textarea v-model="newTask.urls" rows="4" required></textarea>
        </div>
        
        <div class="form-group">
          <label>最大深度:</label>
          <input v-model.number="newTask.max_depth" type="number" min="1" max="10">
        </div>
        
        <div class="form-group">
          <label>并发数:</label>
          <input v-model.number="newTask.max_concurrent" type="number" min="1" max="20">
        </div>
        
        <button type="submit" class="btn btn-primary">创建任务</button>
      </form>
    </div>
    
    <div class="task-list">
      <h2>任务列表</h2>
      <div v-if="tasks.length === 0" class="no-tasks">
        暂无任务
      </div>
      <div v-else class="tasks">
        <div v-for="task in tasks" :key="task.id" class="task-item">
          <h3>{{ task.name }}</h3>
          <p>状态: {{ task.status }}</p>
          <p>创建时间: {{ formatDate(task.created_at) }}</p>
          <div class="task-actions">
            <button @click="startTask(task.id)" v-if="task.status === 'pending'" class="btn btn-success">
              开始
            </button>
            <button @click="stopTask(task.id)" v-if="task.status === 'running'" class="btn btn-warning">
              停止
            </button>
            <button @click="deleteTask(task.id)" class="btn btn-danger">
              删除
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { getTasks, createTask, startTask, stopTask, deleteTask } from '@/api/tasks'

export default {
  name: 'TaskManagementPage',
  data() {
    return {
      tasks: [],
      newTask: {
        name: '',
        urls: '',
        max_depth: 3,
        max_concurrent: 5
      }
    }
  },
  async created() {
    await this.loadTasks()
  },
  methods: {
    async loadTasks() {
      try {
        this.tasks = await getTasks()
      } catch (error) {
        console.error('加载任务失败:', error)
      }
    },
    
    async createTask() {
      try {
        const urls = this.newTask.urls.split('\n').filter(url => url.trim())
        const taskData = {
          name: this.newTask.name,
          urls: urls,
          max_depth: this.newTask.max_depth,
          max_concurrent: this.newTask.max_concurrent
        }
        
        await createTask(taskData)
        
        // 重置表单
        this.newTask = {
          name: '',
          urls: '',
          max_depth: 3,
          max_concurrent: 5
        }
        
        await this.loadTasks()
        alert('任务创建成功！')
      } catch (error) {
        console.error('创建任务失败:', error)
        alert('创建任务失败: ' + error.message)
      }
    },
    
    async startTask(taskId) {
      try {
        await startTask(taskId)
        await this.loadTasks()
      } catch (error) {
        console.error('启动任务失败:', error)
      }
    },
    
    async stopTask(taskId) {
      try {
        await stopTask(taskId)
        await this.loadTasks()
      } catch (error) {
        console.error('停止任务失败:', error)
      }
    },
    
    async deleteTask(taskId) {
      if (confirm('确定要删除这个任务吗？')) {
        try {
          await deleteTask(taskId)
          await this.loadTasks()
        } catch (error) {
          console.error('删除任务失败:', error)
        }
      }
    },
    
    formatDate(dateString) {
      return new Date(dateString).toLocaleString()
    }
  }
}
</script>

<style scoped>
.task-management {
  padding: 20px;
}

.task-form, .task-list {
  background: white;
  padding: 20px;
  margin: 20px 0;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.form-group {
  margin: 15px 0;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.form-group input, .form-group textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.btn {
  padding: 10px 20px;
  margin: 5px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary { background-color: #007bff; color: white; }
.btn-success { background-color: #28a745; color: white; }
.btn-warning { background-color: #ffc107; color: black; }
.btn-danger { background-color: #dc3545; color: white; }

.task-item {
  border: 1px solid #ddd;
  padding: 15px;
  margin: 10px 0;
  border-radius: 4px;
}

.no-tasks {
  text-align: center;
  color: #666;
  padding: 40px;
}
</style>