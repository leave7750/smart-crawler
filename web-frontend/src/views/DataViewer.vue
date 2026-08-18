<template>
  <div class="data-viewer">
    <h1>数据查看</h1>
    
    <div class="data-files">
      <h2>数据文件列表</h2>
      <div v-if="dataFiles.length === 0" class="no-data">
        暂无数据文件
      </div>
      <div v-else class="files-list">
        <div v-for="file in dataFiles" :key="file.id" class="file-item">
          <h3>{{ file.name }}</h3>
          <p>大小: {{ formatSize(file.size) }}</p>
          <p>创建时间: {{ formatDate(file.created_at) }}</p>
          <div class="file-actions">
            <button @click="viewData(file.id)" class="btn btn-primary">查看</button>
            <button @click="deleteData(file.id)" class="btn btn-danger">删除</button>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="currentData" class="data-content">
      <h2>{{ currentFileName }}</h2>
      <pre>{{ JSON.stringify(currentData, null, 2) }}</pre>
    </div>
  </div>
</template>

<script>
import { getDataFiles, getDataFileContent, deleteDataFile } from '@/api/data'

export default {
  name: 'DataViewerPage',
  data() {
    return {
      dataFiles: [],
      currentData: null,
      currentFileName: ''
    }
  },
  async created() {
    await this.loadDataFiles()
  },
  methods: {
    async loadDataFiles() {
      try {
        this.dataFiles = await getDataFiles()
      } catch (error) {
        console.error('加载数据文件失败:', error)
      }
    },
    
    async viewData(fileId) {
      try {
        const file = this.dataFiles.find(f => f.id === fileId)
        if (file) {
          this.currentFileName = file.name
          this.currentData = await getDataFileContent(fileId)
        }
      } catch (error) {
        console.error('查看数据失败:', error)
      }
    },
    
    async deleteData(fileId) {
      if (confirm('确定要删除这个数据文件吗？')) {
        try {
          await deleteDataFile(fileId)
          await this.loadDataFiles()
          if (this.currentData && this.currentFileName) {
            this.currentData = null
            this.currentFileName = ''
          }
        } catch (error) {
          console.error('删除数据文件失败:', error)
        }
      }
    },
    
    formatDate(dateString) {
      return new Date(dateString).toLocaleString()
    },
    
    formatSize(bytes) {
      if (bytes < 1024) {
        return bytes + ' B'
      } else if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(2) + ' KB'
      } else {
        return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
      }
    }
  }
}
</script>

<style scoped>
.data-viewer {
  padding: 20px;
}

.data-files, .data-content {
  background: white;
  padding: 20px;
  margin: 20px 0;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.no-data {
  text-align: center;
  color: #666;
  padding: 40px;
}

.file-item {
  border: 1px solid #ddd;
  padding: 15px;
  margin: 10px 0;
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
.btn-danger { background-color: #dc3545; color: white; }

pre {
  background-color: #f8f9fa;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>