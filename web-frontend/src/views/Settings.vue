<template>
  <div class="settings-page">
    <h1>系统设置</h1>
    
    <div class="settings-form">
      <h2>基本配置</h2>
      <form @submit.prevent="saveSettings">
        <div class="form-group">
          <label>数据存储路径:</label>
          <input v-model="settings.data_path" type="text">
        </div>
        
        <div class="form-group">
          <label>日志级别:</label>
          <select v-model="settings.log_level">
            <option value="DEBUG">调试</option>
            <option value="INFO">信息</option>
            <option value="WARNING">警告</option>
            <option value="ERROR">错误</option>
          </select>
        </div>
        
        <div class="form-group">
          <label>默认并发数:</label>
          <input v-model.number="settings.default_concurrent" type="number" min="1" max="20">
        </div>
        
        <div class="form-group">
          <label>默认爬取深度:</label>
          <input v-model.number="settings.default_depth" type="number" min="1" max="10">
        </div>
        
        <button type="submit" class="btn btn-primary">保存设置</button>
      </form>
    </div>
  </div>
</template>

<script>
import { getSettings, updateSettings } from '@/api/index'

export default {
  name: 'SettingsPage',
  data() {
    return {
      settings: {
        data_path: '',
        log_level: 'INFO',
        default_concurrent: 5,
        default_depth: 3
      }
    }
  },
  async created() {
    await this.loadSettings()
  },
  methods: {
    async loadSettings() {
      try {
        const settings = await getSettings()
        this.settings = { ...this.settings, ...settings }
      } catch (error) {
        console.error('加载设置失败:', error)
      }
    },
    
    async saveSettings() {
      try {
        await updateSettings(this.settings)
        alert('设置保存成功！')
      } catch (error) {
        console.error('保存设置失败:', error)
        alert('保存设置失败: ' + error.message)
      }
    }
  }
}
</script>

<style scoped>
.settings-page {
  padding: 20px;
}

.settings-form {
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

.form-group input, .form-group select {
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

.btn-primary {
  background-color: #007bff;
  color: white;
}
</style>