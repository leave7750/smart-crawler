import { taskAPI } from './tasks';
import { dataAPI } from './data';

// 系统设置API
export const getSettings = () => {
  return {
    data_path: './data',
    log_level: 'INFO',
    default_concurrent: 5,
    default_depth: 3
  };
};

export const updateSettings = (settings) => {
  console.log('保存设置:', settings);
  return Promise.resolve({ success: true });
};

// 系统状态API
export const getSystemStats = () => {
  return Promise.resolve({
    cpu_usage: Math.floor(Math.random() * 100),
    memory_usage: Math.floor(Math.random() * 100),
    disk_usage: Math.floor(Math.random() * 100),
    active_tasks: Math.floor(Math.random() * 5),
    completed_tasks: Math.floor(Math.random() * 20)
  });
};

// WebSocket管理器
export const wsManager = {
  connect() {
    console.log('WebSocket连接已建立');
  },
  disconnect() {
    console.log('WebSocket连接已断开');
  }
};

export { taskAPI, dataAPI };
export default {
  taskAPI,
  dataAPI,
  wsManager
};