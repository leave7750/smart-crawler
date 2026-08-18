import request from './request';

// 数据相关API
export const dataAPI = {
  // 获取爬取的数据列表
  getDataList(params = {}) {
    return request({
      url: '/data',
      method: 'get',
      params
    });
  },

  // 获取数据详情
  getDataDetail(dataId) {
    return request({
      url: `/data/${dataId}`,
      method: 'get'
    });
  },

  // 删除数据
  deleteData(dataId) {
    return request({
      url: `/data/${dataId}`,
      method: 'delete'
    });
  },

  // 批量删除数据
  batchDeleteData(dataIds) {
    return request({
      url: '/data/batch-delete',
      method: 'post',
      data: { ids: dataIds }
    });
  },

  // 导出数据
  exportData(params = {}) {
    return request({
      url: '/data/export',
      method: 'get',
      params,
      responseType: 'blob' // 重要：用于处理文件下载
    });
  },

  // 获取数据统计
  getDataStats() {
    return request({
      url: '/data/stats',
      method: 'get'
    });
  },

  // 搜索数据
  searchData(keyword, params = {}) {
    return request({
      url: '/data/search',
      method: 'get',
      params: {
        keyword,
        ...params
      }
    });
  },

  // 获取数据文件列表
  getDataFiles(params = {}) {
    return request({
      url: '/data',
      method: 'get',
      params
    });
  },

  // 获取数据文件内容
  getDataFileContent(fileId) {
    return request({
      url: `/data/files/${fileId}/content`,
      method: 'get'
    });
  },

  // 删除数据文件
  deleteDataFile(fileId) {
    return request({
      url: `/data/files/${fileId}`,
      method: 'delete'
    });
  }
};

// 导出简化API函数
export const getDataFiles = () => dataAPI.getDataFiles();
export const getDataFileContent = (id) => dataAPI.getDataFileContent(id);
export const deleteDataFile = (id) => dataAPI.deleteDataFile(id);

export default dataAPI;