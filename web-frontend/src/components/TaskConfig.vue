<template>
  <el-card class="task-config-card">
    <template #header>
      <div class="card-header">
        <span>爬虫任务配置</span>
        <el-tag type="info" size="small">智能配置</el-tag>
      </div>
    </template>
    
    <el-form 
      ref="taskFormRef"
      :model="taskConfig" 
      :rules="rules"
      label-width="120px"
      class="task-form"
    >
      <el-form-item label="起始URL" prop="start_urls">
        <el-input
          v-model="taskConfig.start_urls"
          type="textarea"
          :rows="3"
          placeholder="请输入起始URL，多个URL用逗号或换行分隔&#10;例如：https://example.com, https://test.com"
        />
        <div class="form-tip">建议从网站首页或分类页面开始爬取</div>
      </el-form-item>
      
      <el-form-item label="最大深度" prop="max_depth">
        <el-slider
          v-model="taskConfig.max_depth"
          :min="1"
          :max="10"
          show-input
          show-stops
        />
        <div class="form-tip">控制爬取的链接层级深度，深度越大爬取范围越广</div>
      </el-form-item>
      
      <el-form-item label="并发数" prop="max_concurrent">
        <el-slider
          v-model="taskConfig.max_concurrent"
          :min="1"
          :max="20"
          show-input
          show-stops
        />
        <div class="form-tip">同时进行的爬取任务数量，数值越高速度越快但压力越大</div>
      </el-form-item>
      
      <el-form-item label="延迟时间" prop="delay">
        <el-slider
          v-model="taskConfig.delay"
          :min="0.5"
          :max="5"
          :step="0.5"
          show-input
          show-stops
        />
        <div class="form-tip">每次请求间隔时间(秒)，建议设置1-3秒避免被封</div>
      </el-form-item>
      
      <el-form-item label="超时时间" prop="timeout">
        <el-input-number
          v-model="taskConfig.timeout"
          :min="10"
          :max="120"
          :step="5"
        />
        <span class="unit">秒</span>
        <div class="form-tip">单个页面请求的超时时间</div>
      </el-form-item>
      
      <el-form-item label="重试次数" prop="retries">
        <el-input-number
          v-model="taskConfig.retries"
          :min="0"
          :max="5"
        />
        <div class="form-tip">请求失败时的重试次数</div>
      </el-form-item>
      
      <el-form-item label="关键词过滤" prop="keywords">
        <el-input
          v-model="taskConfig.keywords"
          placeholder="可选：输入关键词过滤，多个用逗号分隔"
        />
        <div class="form-tip">只爬取包含指定关键词的页面内容</div>
      </el-form-item>
      
      <el-form-item>
        <el-button 
          type="primary" 
          size="large"
          @click="startTask"
          :loading="loading"
          :icon="loading ? 'Loading' : 'VideoPlay'"
        >
          {{ loading ? '启动中...' : '开始爬取' }}
        </el-button>
        <el-button 
          @click="resetForm"
          size="large"
          :disabled="loading"
        >
          重置配置
        </el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<script>
import { defineComponent, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { startCrawlerTask } from '@/api/tasks'

export default defineComponent({
  name: 'TaskConfig',
  setup() {
    const taskFormRef = ref()
    const loading = ref(false)
    
    const taskConfig = reactive({
      start_urls: 'https://example.com',
      max_depth: 3,
      max_concurrent: 5,
      delay: 1.0,
      timeout: 30,
      retries: 3,
      keywords: ''
    })
    
    const rules = {
      start_urls: [
        { required: true, message: '请输入起始URL', trigger: 'blur' },
        { validator: validateUrls, trigger: 'blur' }
      ],
      max_depth: [
        { required: true, message: '请设置最大深度', trigger: 'change' }
      ],
      max_concurrent: [
        { required: true, message: '请设置并发数', trigger: 'change' }
      ],
      delay: [
        { required: true, message: '请设置延迟时间', trigger: 'change' }
      ],
      timeout: [
        { required: true, message: '请设置超时时间', trigger: 'change' }
      ],
      retries: [
        { required: true, message: '请设置重试次数', trigger: 'change' }
      ]
    }
    
    function validateUrls(rule, value, callback) {
      if (!value) {
        callback(new Error('请输入起始URL'))
        return
      }
      
      const urls = value.split(/[,\n]/).map(url => url.trim()).filter(url => url)
      const urlPattern = /^https?:\/\/([\w-]+\.)+[\w-]+(\/[\w-./?%&=]*)?$/
      
      const invalidUrls = urls.filter(url => !urlPattern.test(url))
      
      if (invalidUrls.length > 0) {
        callback(new Error(`以下URL格式不正确: ${invalidUrls.join(', ')}`))
      } else {
        callback()
      }
    }
    
    const startTask = async () => {
      if (!taskFormRef.value) return
      
      try {
        await taskFormRef.value.validate()
        loading.value = true
        
        // 处理URL格式
        const urls = taskConfig.start_urls.split(/[,\n]/).map(url => url.trim()).filter(url => url)
        
        const taskData = {
          start_urls: urls,
          max_depth: taskConfig.max_depth,
          max_concurrent: taskConfig.max_concurrent,
          delay: taskConfig.delay,
          timeout: taskConfig.timeout,
          retries: taskConfig.retries,
          keywords: taskConfig.keywords ? taskConfig.keywords.split(',').map(k => k.trim()) : []
        }
        
        const response = await startCrawlerTask(taskData)
        
        ElMessage({
          message: '爬虫任务启动成功！',
          type: 'success',
          duration: 3000
        })
        
        // 重置表单
        resetForm()
        
        // 可以在这里添加跳转到监控页面的逻辑
        console.log('Task started:', response.data)
        
      } catch (error) {
        console.error('Failed to start task:', error)
        ElMessage({
          message: error.message || '启动任务失败，请检查配置',
          type: 'error',
          duration: 5000
        })
      } finally {
        loading.value = false
      }
    }
    
    const resetForm = () => {
      if (taskFormRef.value) {
        taskFormRef.value.resetFields()
      }
      Object.assign(taskConfig, {
        start_urls: 'https://example.com',
        max_depth: 3,
        max_concurrent: 5,
        delay: 1.0,
        timeout: 30,
        retries: 3,
        keywords: ''
      })
    }
    
    return {
      taskFormRef,
      taskConfig,
      rules,
      loading,
      startTask,
      resetForm
    }
  }
})
</script>

<style scoped>
.task-config-card {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header span {
  font-size: 18px;
  font-weight: 600;
}

.task-form {
  padding: 20px 0;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
  line-height: 1.4;
}

.unit {
  margin-left: 8px;
  color: #909399;
}

.el-form-item {
  margin-bottom: 25px;
}

.el-slider {
  width: 300px;
}

.el-input-number {
  width: 120px;
}

.el-textarea {
  width: 100%;
}
</style>