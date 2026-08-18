import request from './request.js';

// 任务相关API
export const taskAPI = {
  // 启动爬虫任务
  startCrawlerTask(data) {
    return request({
      url: '/tasks/start',
      method: 'post',
      data
    });
  },

  // 停止爬虫任务
  stopCrawlerTask(taskId) {
    return request({
      url: `/tasks/${taskId}/stop`,
      method: 'post'
    });
  },

  // 获取任务列表
  getTaskList(params = {}) {
    return request({
      url: '/tasks',
      method: 'get',
      params
    });
  },

  // 获取任务详情
  getTaskDetail(taskId) {
    return request({
      url: `/tasks/${taskId}`,
      method: 'get'
    });
  },

  // 获取任务状态统计
  getTaskStats() {
    return request({
      url: '/tasks/stats',
      method: 'get'
    });
  },

  // 删除任务
  deleteTask(taskId) {
    return request({
      url: `/tasks/${taskId}`,
      method: 'delete'
    });
  },

  // 获取任务日志
  getTaskLogs(taskId, params = {}) {
    return request({
      url: `/tasks/${taskId}/logs`,
      method: 'get',
      params
    });
  }
};

// 导出简化API函数
export const getTasks = () => taskAPI.getTaskList();
export const getTaskDetail = (id) => taskAPI.getTaskDetail(id);
export const createTask = (data) => request({
  url: '/tasks',
  method: 'post',
  data
});
export const startTask = (id) => request({
  url: `/tasks/${id}/start`,
  method: 'post'
});
export const stopTask = (id) => taskAPI.stopCrawlerTask(id);
export const deleteTask = (id) => {
  if (!id) return Promise.reject(new Error('任务ID不能为空'));
  return taskAPI.deleteTask(id);
};

export default taskAPI;