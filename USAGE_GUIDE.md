# 智能爬虫代理系统使用指南

## 目录
- [项目概述](#项目概述)
- [系统架构](#系统架构)
- [环境要求](#环境要求)
- [安装步骤](#安装步骤)
- [快速开始 🚀](#快速开始-)
- [Web界面使用](#web界面使用)
- [API接口使用](#api接口使用)
- [命令行使用](#命令行使用)
- [脚本文件详细说明](#脚本文件详细说明)
- [高级配置](#高级配置)
- [输出文件说明](#输出文件说明)
- [数据格式说明](#数据格式说明)
- [性能调优建议](#性能调优建议)
- [故障排除](#故障排除)
- [最佳实践](#最佳实践)
- [扩展功能](#扩展功能)
- [更新日志](#更新日志)

## 项目概述

这是一个基于Python的异步智能爬虫系统，支持多线程并发爬取、智能解析、数据存储和监控功能。系统包含完整的Web前端界面和REST API，提供可视化的任务管理和实时监控功能。

## 系统架构

### 🏗️ 系统组件
- **Web前端**: 基于Vue.js的现代化界面，支持任务配置、实时监控、数据查看
- **后端API**: FastAPI构建的RESTful服务，提供任务管理和数据操作接口
- **爬虫引擎**: 异步智能爬虫，支持并发控制和智能解析
- **WebSocket**: 实时通信，支持进度推送和日志广播
- **数据存储**: 支持JSON/CSV格式导出，内置数据管理功能

### 📁 项目目录结构
```
AI Agent/
├── backend/                 # FastAPI后端服务
│   ├── main.py             # 主服务入口
│   ├── api/                # API路由
│   ├── core/               # 核心功能
│   ├── models/             # 数据模型
│   ├── websocket/          # WebSocket处理
│   └── requirements.txt    # 后端依赖
├── web-frontend/           # Vue.js前端界面
│   ├── src/
│   │   ├── components/     # Vue组件
│   │   ├── views/          # 页面视图
│   │   ├── services/       # API服务
│   │   ├── store/          # 状态管理
│   │   └── config/         # 配置文件
│   ├── public/             # 静态资源
│   └── package.json        # 前端依赖
├── crawler_agent/          # 爬虫核心模块
│   ├── core/
│   │   ├── agent.py        # 主爬虫类
│   │   ├── crawler.py      # 爬虫核心
│   │   └── task_manager.py # 任务管理
│   ├── parsers/            # 数据解析器
│   ├── utils/              # 工具函数
│   └── config/             # 配置文件
├── data/                   # 数据存储目录
├── logs/                   # 日志文件目录
├── examples/               # 示例代码
├── scripts/                # 脚本文件
└── USAGE_GUIDE.md         # 使用指南
```

### 🔧 技术栈
- **前端**: Vue.js 3, Element Plus, ECharts, Axios
- **后端**: FastAPI, WebSocket, Pydantic, asyncio
- **爬虫**: aiohttp, BeautifulSoup4, lxml, asyncio
- **存储**: 内置SQLite，支持JSON/CSV导出

## 环境要求

- Python 3.7+
- Node.js 14+ (用于前端开发)
- Windows/Linux/macOS 操作系统
- 网络连接

## 安装步骤

### 1. 后端环境安装
```bash
# 安装后端依赖
cd backend
pip install -r requirements.txt
```

### 2. 前端环境安装
```bash
# 安装前端依赖
cd web-frontend
npm install
```

### 3. 配置文件
系统提供默认配置，无需手动配置即可运行。如需自定义，可编辑后端配置文件。

## 快速开始 🚀

### 🌐 Web界面方式（推荐）

系统提供完整的Web界面，无需命令行操作：

#### 1. 启动服务
```bash
# 启动后端API服务（端口8000）
cd backend
python main.py

# 启动前端界面（端口8080）
cd web-frontend
npm run serve
```

#### 2. 访问系统
- 打开浏览器访问: http://localhost:8080
- 使用可视化界面创建和管理爬虫任务
- 实时查看爬取进度和结果数据

#### 3. Web界面功能
- **任务管理**: 创建、启动、停止、删除爬虫任务
- **实时监控**: 查看爬取进度、日志、统计数据
- **数据查看**: 浏览爬取的数据，支持搜索和过滤
- **可视化图表**: 实时展示爬取状态和性能指标

### 🚀 Web界面方式（推荐）

系统提供完整的Web界面，无需命令行操作：

#### 1. 启动服务
```bash
# 启动后端API服务（端口8000）
cd backend
python main.py

# 启动前端界面（端口8080）
cd web-frontend
npm run serve
```

#### 2. 访问系统
- 打开浏览器访问: http://localhost:8080
- 使用可视化界面创建和管理爬虫任务
- 实时查看爬取进度和结果数据

#### 3. Web界面功能
- **任务管理**: 创建、启动、停止、删除爬虫任务
- **实时监控**: 查看爬取进度、日志、统计数据
- **数据查看**: 浏览爬取的数据，支持搜索和过滤
- **可视化图表**: 实时展示爬取状态和性能指标

#### 4. 使用步骤
1. **访问Web界面**: 打开浏览器访问 http://localhost:8080，进入系统主界面。
2. **创建爬虫任务**: 点击"新建任务"按钮，填写任务名称和起始URL，设置爬取参数（深度、并发数、延迟等），选择数据提取规则，点击"创建任务"提交。
3. **启动和管理任务**: 在任务列表中找到创建的任务，点击"启动"按钮开始爬取，查看实时进度和日志输出，可随时"暂停"或"停止"任务，任务完成后查看爬取结果。
4. **查看和分析数据**: 切换到"数据管理"页面，查看爬取到的数据列表，使用搜索框过滤特定数据，点击"详情"查看完整信息，导出数据为JSON或CSV格式。

#### 5. 实时监控功能
- **任务状态监控**: 实时进度百分比、状态指示、速度统计、错误统计
- **日志实时输出**: 彩色日志、自动滚动、日志过滤、日志搜索
- **数据可视化**: 进度图表、速度图表、状态分布饼图、错误统计柱状图

#### 6. 高级功能
- **批量操作**: 批量启动、停止、删除、导出
- **任务模板**: 保存模板、使用模板、模板管理、共享模板
- **定时任务**: 定时启动、循环执行、条件触发、调度管理

### 🎯 一键脚本方式

我们为你准备了一键运行脚本，**无需记忆复杂命令**，双击即可运行！

#### 🎯 Windows用户
```bash
# 方法1：双击运行（最简单）
double-click: quick_start.bat

# 方法2：命令行运行
quick_start.bat
```

#### 🐧 PowerShell用户
```powershell
# 运行GitHub示例
.\run_examples.ps1

# 或者交互式选择
.\run_all_examples.bat
```

#### 📋 可用脚本说明
| 脚本文件 | 功能 | 使用方式 |
|---------|------|----------|
| `quick_start.bat` | 最简单的快速开始 | 双击运行 |
| `run_examples.bat` | 运行GitHub示例 | 双击运行 |
| `run_all_examples.bat` | 交互式菜单选择 | 双击运行，输入数字选择 |
| `run_examples.ps1` | PowerShell版本 | PowerShell中运行 |

#### 🎮 交互式菜单
运行 `run_all_examples.bat` 后，你会看到：
```
智能爬虫代理系统 - 示例运行脚本合集
========================================
请选择要运行的示例：
1. GitHub Python项目爬取
2. 百度网页爬取
3. 新闻网站爬取
4. 电商商品爬取
5. 企业官网爬取
6. 自定义URL爬取

请输入选择(1-6):
```

### 🛠️ 命令行方式

适用于高级用户和自动化脚本：

#### 基础命令行参数
```bash
python main.py [参数]
```

#### 必需参数
- `--urls`: 起始URL（多个URL用逗号分隔）

#### 可选参数
- `--config`: 配置文件路径（默认：config/config.yaml）
- `--max-pages`: 最大爬取页面数（默认：100）
- `--workers`: 工作线程数（默认：5）
- `--delay`: 请求延迟秒数（默认：1）
- `--output`: 输出目录（默认：data/）
- `--format`: 输出格式（json/csv，默认：json）
- `--log-level`: 日志级别（DEBUG/INFO/WARNING/ERROR，默认：INFO）
- `--timeout`: 请求超时时间（默认：30秒）
- `--retries`: 重试次数（默认：3）

## Web界面使用

### 🖥️ 界面功能概览

系统提供直观易用的Web界面，主要功能包括：

#### 1. 任务管理面板
- **创建任务**: 输入任务名称、起始URL、爬取参数
- **任务列表**: 查看所有任务状态（待运行/运行中/已完成/失败）
- **操作控制**: 启动、停止、删除任务
- **进度监控**: 实时显示爬取进度百分比

#### 2. 实时监控
- **进度条**: 可视化显示当前任务进度
- **日志输出**: 实时显示爬取日志和状态信息
- **统计数据**: 显示爬取页面数、数据量、错误率等
- **性能指标**: 响应时间、并发数、成功率等

#### 3. 数据查看
- **数据列表**: 表格形式展示爬取的数据
- **详情查看**: 点击可查看单条数据的详细信息
- **搜索过滤**: 支持按URL、标题、内容等条件筛选
- **数据导出**: 支持导出为JSON或CSV格式

#### 4. 可视化图表
- **任务统计**: 饼图显示任务状态分布
- **趋势图表**: 折线图显示爬取速度变化
- **性能监控**: 实时监控CPU、内存使用情况

### 🚀 使用步骤

1. **访问系统**: 打开浏览器访问 http://localhost:8080
2. **创建任务**: 点击"新建任务"，填写任务信息
3. **启动任务**: 点击"开始爬取"按钮启动任务
4. **监控进度**: 在任务列表中查看实时进度
5. **查看数据**: 任务完成后在数据面板查看结果

## API接口使用

### 🔌 API概览

系统提供完整的RESTful API和WebSocket支持：

#### 1. 任务管理API
- `POST /api/tasks` - 创建任务
- `GET /api/tasks` - 获取任务列表
- `GET /api/tasks/{task_id}` - 获取任务详情
- `PUT /api/tasks/{task_id}/start` - 启动任务
- `PUT /api/tasks/{task_id}/stop` - 停止任务
- `DELETE /api/tasks/{task_id}` - 删除任务

#### 2. 数据管理API
- `GET /api/data` - 获取爬取数据
- `GET /api/data/{data_id}` - 获取数据详情
- `DELETE /api/data/{data_id}` - 删除数据
- `GET /api/export/{format}` - 导出数据

#### 3. 统计信息API
- `GET /api/stats` - 获取统计信息
- `GET /api/stats/tasks` - 任务统计
- `GET /api/stats/performance` - 性能统计

#### 4. WebSocket接口
- `ws://localhost:8000/ws` - 实时日志推送
- `ws://localhost:8000/ws/tasks/{task_id}` - 任务状态推送

### 🔌 使用示例

#### 创建任务
```bash
curl -X POST "http://localhost:8000/api/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "GitHub爬虫任务",
    "start_urls": ["https://github.com/search?q=python"],
    "max_depth": 3,
    "max_concurrent": 5,
    "delay": 1.0
  }'
```

#### 获取任务状态
```bash
curl "http://localhost:8000/api/tasks/task_20241010_123456"
```

#### 获取爬取数据
```bash
curl "http://localhost:8000/api/data?task_id=task_20241010_123456&limit=50"
```

#### 3. 获取任务列表（带分页）
```bash
curl "http://localhost:8000/api/tasks?page=1&page_size=10&status=running"
```

#### 4. 获取爬取数据
```bash
curl "http://localhost:8000/api/data?task_id=task_123&page=1&page_size=20"
```

#### 5. 导出数据
```bash
curl "http://localhost:8000/api/export/json?task_id=task_123" -o data.json
curl "http://localhost:8000/api/export/csv?task_id=task_123" -o data.csv
```

#### 6. WebSocket连接
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/tasks/task_123');

socket.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('收到更新:', data);
};
```

### 🛠️ 集成开发

#### 1. Python集成
```python
import requests
import asyncio
import websockets
import json

# 创建任务
async def create_task():
    task_data = {
        "name": "Python集成任务",
        "start_urls": ["https://example.com"],
        "max_depth": 2,
        "max_concurrent": 3
    }
    
    response = requests.post(
        "http://localhost:8000/api/tasks",
        json=task_data
    )
    
    return response.json()

# WebSocket监听
async def listen_logs(task_id):
    uri = f"ws://localhost:8000/ws/tasks/{task_id}"
    
    async with websockets.connect(uri) as websocket:
        async for message in websocket:
            data = json.loads(message)
            print(f"[{data['level']}] {data['message']}")

# 使用示例
task = asyncio.run(create_task())
asyncio.run(listen_logs(task['id']))
```

#### 2. JavaScript集成
```javascript
// 使用fetch API
class CrawlerAPI {
  constructor(baseUrl = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }
  
  async createTask(taskData) {
    const response = await fetch(`${this.baseUrl}/api/tasks`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(taskData)
    });
    
    return await response.json();
  }
  
  async getTaskStatus(taskId) {
    const response = await fetch(`${this.baseUrl}/api/tasks/${taskId}`);
    return await response.json();
  }
  
  connectWebSocket(taskId) {
    const socket = new WebSocket(`ws://localhost:8000/ws/tasks/${taskId}`);
    
    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      this.handleUpdate(data);
    };
    
    return socket;
  }
  
  handleUpdate(data) {
    console.log('Task update:', data);
    // 处理更新数据
  }
}

// 使用示例
const api = new CrawlerAPI();

// 创建任务
const task = await api.createTask({
  name: 'JavaScript集成任务',
  start_urls: ['https://example.com'],
  max_depth: 2,
  max_concurrent: 3
});

// 连接WebSocket
const socket = api.connectWebSocket(task.id);
```

### 📊 响应格式

#### 成功响应
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": "task_123",
    "name": "GitHub爬虫",
    "status": "running",
    "progress": 45.5,
    "created_at": "2025-10-15T10:30:00Z"
  }
}
```

#### 错误响应
```json
{
  "code": 400,
  "message": "参数错误",
  "error": {
    "field": "start_urls",
    "message": "起始URL不能为空"
  }
}
```

### 🔒 安全设置

#### 1. CORS配置
后端默认允许所有跨域请求，生产环境建议配置：
```python
# backend/config.py
CORS_ORIGINS = [
    "http://localhost:8080",
    "https://your-domain.com"
]
```

#### 2. 速率限制
```python
# backend/main.py
from slowapi import Limiter

limiter = Limiter(key_func=lambda: "global")
app.state.limiter = limiter

@app.post("/api/tasks")
@limiter.limit("10/minute")
async def create_task():
    pass
```
```

## 命令行使用

### 💻 基础命令

#### 1. 直接运行爬虫
```bash
# 基础爬虫（当前目录）
python -m crawler_agent.crawler https://example.com

# 指定输出文件
python -m crawler_agent.crawler https://example.com -o data.json

# 设置爬取深度
python -m crawler_agent.crawler https://example.com --max-depth 3
```

#### 2. 使用任务管理器
```bash
# 创建任务
python -m crawler_agent.task_manager create --name "测试任务" --url https://example.com

# 启动任务
python -m crawler_agent.task_manager start --task-id task_123

# 查看任务状态
python -m crawler_agent.task_manager status --task-id task_123

# 停止任务
python -m crawler_agent.task_manager stop --task-id task_123
```

### 🎯 高级用法

#### 1. 批量爬取
```bash
# 从文件读取URL列表
python -m crawler_agent.crawler --url-list urls.txt --output results.json

# 多进程并发
python -m crawler_agent.crawler https://example.com --workers 8 --async
```

#### 2. 自定义配置
```bash
# 使用配置文件
python -m crawler_agent.crawler https://example.com --config custom_config.yaml

# 命令行参数覆盖
python -m crawler_agent.crawler https://example.com \
  --max-concurrent 10 \
  --delay 0.5 \
  --timeout 60 \
  --user-agent "CustomBot/1.0"
```

#### 3. 数据导出
```bash
# 导出为CSV
python -m crawler_agent.export --format csv --task-id task_123 --output data.csv

# 导出为JSON
python -m crawler_agent.export --format json --task-id task_123 --output data.json

# 导出特定字段
python -m crawler_agent.export --format csv --fields title,url,date --output filtered.csv
```

### 🚀 完整命令行示例

#### 1. GitHub仓库爬取
```bash
# 爬取GitHub趋势项目
python -m crawler_agent.crawler https://github.com/trending \
  --max-depth 2 \
  --max-concurrent 5 \
  --delay 1.0 \
  --output github_trending.json \
  --extract-links \
  --extract-media \
  --follow-redirects
```

#### 2. 电商网站爬取
```bash
# 爬取商品信息
python -m crawler_agent.crawler https://shop.example.com \
  --max-depth 3 \
  --max-concurrent 3 \
  --delay 2.0 \
  --timeout 30 \
  --user-agent "Mozilla/5.0 (compatible; ProductBot/1.0)" \
  --custom-headers "Accept:text/html,application/xhtml+xml" \
  --extract-patterns "price:\\d+\\.\\d+,name:[\\w\\s]+" \
  --output products.json
```

#### 3. 新闻网站爬取
```bash
# 爬取新闻文章
python -m crawler_agent.crawler https://news.example.com \
  --max-depth 2 \
  --max-concurrent 4 \
  --delay 1.5 \
  --respect-robots \
  --extract-content \
  --date-filter "2024-01-01" \
  --output news_articles.json
```

### 📊 命令行监控

#### 1. 实时进度显示
```bash
# 显示进度条
python -m crawler_agent.crawler https://example.com --show-progress

# 详细日志输出
python -m crawler_agent.crawler https://example.com --verbose --log-level INFO

# 保存日志到文件
python -m crawler_agent.crawler https://example.com --log-file crawl.log
```

#### 2. 性能统计
```bash
# 显示性能统计
python -m crawler_agent.crawler https://example.com --stats

# 导出性能报告
python -m crawler_agent.crawler https://example.com --stats-file performance.json

# 内存使用监控
python -m crawler_agent.crawler https://example.com --memory-limit 2048
```

### 🔧 调试和故障排除

#### 1. 调试模式
```bash
# 启用调试模式
python -m crawler_agent.crawler https://example.com --debug

# 保存中间结果
python -m crawler_agent.crawler https://example.com --save-intermediate

# 断点续爬
python -m crawler_agent.crawler https://example.com --resume
```

#### 2. 网络调试
```bash
# 显示HTTP请求详情
python -m crawler_agent.crawler https://example.com --http-debug

# 保存响应内容
python -m crawler_agent.crawler https://example.com --save-responses

# 代理设置
python -m crawler_agent.crawler https://example.com --proxy http://127.0.0.1:8080
```

#### 3. 错误处理
```bash
# 忽略SSL验证
python -m crawler_agent.crawler https://example.com --ignore-ssl

# 重试机制
python -m crawler_agent.crawler https://example.com --max-retries 5 --retry-delay 2

# 错误日志
python -m crawler_agent.crawler https://example.com --error-log errors.json
```

### 📋 命令行参数说明

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--urls` | 起始URL（必需） | - | `https://example.com` |
| `--max-pages` | 最大爬取页面数 | 100 | `50` |
| `--workers` | 工作线程数 | 5 | `3` |
| `--delay` | 请求延迟（秒） | 1.0 | `2.5` |
| `--timeout` | 请求超时时间（秒） | 30 | `60` |
| `--retries` | 重试次数 | 3 | `5` |
| `--format` | 输出格式（json/csv） | json | `csv` |
| `--output` | 输出目录 | data/ | `./my_data/` |
| `--log-level` | 日志级别 | INFO | `DEBUG` |

## 高级配置

### 🎨 Web界面自定义配置

#### 前端配置
编辑 `web-frontend/src/config/index.js`：
```javascript
export default {
  // API基础地址
  apiBaseUrl: process.env.VUE_APP_API_BASE_URL || 'http://localhost:8000',
  
  // 默认任务配置
  defaultTaskConfig: {
    max_depth: 3,
    max_concurrent: 5,
    delay: 1.0,
    timeout: 30
  },
  
  // 界面设置
  refreshInterval: 2000,  // 自动刷新间隔（毫秒）
  pageSize: 20,           // 每页显示条数
  theme: 'light'          // 主题：light/dark
}
```

#### 后端配置
编辑 `backend/config.py`：
```python
# API配置
API_HOST = "0.0.0.0"
API_PORT = 8000
CORS_ORIGINS = ["*"]

# 爬虫配置
DEFAULT_MAX_DEPTH = 3
DEFAULT_MAX_CONCURRENT = 5
DEFAULT_DELAY = 1.0
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

# 存储配置
DATA_RETENTION_DAYS = 30
CLEANUP_INTERVAL_HOURS = 24
```

### 🔧 自定义解析规则
编辑 `crawler_agent/parsers/` 目录下的解析器文件，添加特定网站的解析规则。

### 💾 数据存储配置
在配置文件中设置存储选项：
```yaml
storage:
  format: json              # 存储格式
  compression: true        # 是否压缩
  batch_size: 100          # 批量存储大小
  cleanup_days: 30         # 数据保留天数
```

### 🌐 代理设置
```yaml
downloader:
  proxy:
    enabled: true
    http_proxy: "http://proxy.example.com:8080"
    https_proxy: "https://proxy.example.com:8080"
```

### 🛡️ 反爬虫设置
```yaml
downloader:
  headers:
    User-Agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    Accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
  cookie_jar: true          # 启用cookie
  follow_redirects: true    # 跟随重定向
```

### ⚡ 性能优化配置
```yaml
performance:
  max_workers: 10          # 最大工作线程数
  queue_size: 1000        # 任务队列大小
  batch_size: 50          # 批处理大小
  memory_limit: 2048     # 内存限制（MB）
  cpu_limit: 80          # CPU使用限制（%）
```

## 脚本文件详细说明

### 一键运行脚本

#### 1. quick_start.bat
```batch
@echo off
echo 🚀 智能爬虫代理系统 - 快速开始
echo =================================
echo 正在运行GitHub Python项目爬取示例...
python main.py --urls https://github.com/search?q=python --max-pages 50 --delay 2 --output data/github/
pause
```
**功能**: 最简单的快速开始，爬取GitHub Python项目

#### 2. run_examples.bat
```batch
@echo off
echo 📚 智能爬虫代理系统 - 示例运行
echo ================================
echo 运行GitHub Python项目爬取...
python main.py --urls https://github.com/search?q=python --max-pages 30 --workers 3 --delay 1.5 --format json
pause
```
**功能**: 标准GitHub示例，参数更保守

#### 3. run_all_examples.bat
```batch
@echo off
echo 🎯 智能爬虫代理系统 - 交互式示例合集
echo ======================================
echo 请选择要运行的示例：
echo 1. GitHub Python项目爬取
echo 2. 百度网页爬取
echo 3. 新闻网站爬取
echo 4. 电商商品爬取
echo 5. 企业官网爬取
echo 6. 自定义URL爬取
set /p choice="请输入选择(1-6): "
if "%choice%"=="1" python main.py --urls https://github.com/search?q=python --max-pages 50
if "%choice%"=="2" python main.py --urls https://baidu.com --max-pages 20 --delay 3
if "%choice%"=="3" python main.py --urls https://news.sina.com.cn --max-pages 30 --workers 2
if "%choice%"=="4" python main.py --urls https://item.jd.com --max-pages 25 --timeout 45
if "%choice%"=="5" python main.py --urls https://www.company.com --max-pages 15 --delay 2
if "%choice%"=="6" set /p url="请输入自定义URL: " && python main.py --urls "%url%" --max-pages 10
pause
```
**功能**: 提供6种不同场景的交互式选择

#### 4. run_examples.ps1 (PowerShell版本)
```powershell
Write-Host "🚀 智能爬虫代理系统 - PowerShell示例" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

$urls = @(
    "https://github.com/search?q=python",
    "https://github.com/search?q=javascript",
    "https://github.com/search?q=machine+learning"
)

foreach ($url in $urls) {
    Write-Host "爬取: $url" -ForegroundColor Yellow
    python main.py --urls $url --max-pages 20 --workers 2 --delay 2 --format json
    Start-Sleep -Seconds 3
}

Write-Host "所有爬取任务完成！" -ForegroundColor Green
```
**功能**: PowerShell版本的批量爬取

### 脚本使用技巧

#### 修改脚本参数
1. 右键点击 `.bat` 文件 → 选择"编辑"
2. 修改 `python main.py` 后面的参数
3. 保存文件，双击运行即可

#### 创建自定义脚本
创建新文件 `my_crawler.bat`：
```batch
@echo off
echo 🎯 我的自定义爬虫
echo ===============
python main.py --urls %1 --max-pages %2 --workers 4 --delay 1.5
pause
```
使用方法：`my_crawler.bat "https://example.com" 50`

## 输出文件说明

### 1. 数据文件
- 位置：`data/` 目录
- 格式：`crawler_data_YYYYMMDD_HHMMSS_XXX.json`
- 内容：包含爬取的网页数据、元数据、链接等信息

### 2. 日志文件
- `logs/crawler.log`: 运行日志（所有操作记录）
- `logs/crawler_errors.log`: 错误日志（仅错误信息）

### 3. 日志轮转
- 单个日志文件最大10MB
- 保留5个备份文件
- 自动清理旧日志

## 数据格式说明

爬取的数据包含以下字段：
```json
{
  "url": "https://example.com",
  "title": "页面标题",
  "content": "页面主要内容",
  "metadata": {
    "description": "页面描述",
    "keywords": "关键词",
    "author": "作者"
  },
  "links": ["链接1", "链接2"],
  "images": ["图片1", "图片2"],
  "text_content": "纯文本内容",
  "structured_data": {},
  "content_type": "text/html",
  "content_length": 1024,
  "parse_time": 0.123,
  "process_time": 0.456,
  "storage_time": "2025-09-26 15:17:55"
}
```

## 性能调优建议

### 1. 并发设置
- 小型网站：`--workers 1-3`
- 中型网站：`--workers 3-5`
- 大型网站：`--workers 5-10`

### 2. 延迟设置
-  polite爬取：`--delay 2-5`
- 正常爬取：`--delay 1-2`
- 快速爬取：`--delay 0.5-1`

### 3. 超时设置
- 国内网站：`--timeout 30`
- 国外网站：`--timeout 60`
- 慢速网站：`--timeout 120`

## 故障排除

### 🔍 常见问题

#### 1. 安装问题
- **问题**: `pip install` 失败
- **解决**: 
  ```bash
  # 升级pip
  python -m pip install --upgrade pip
  
  # 使用国内镜像
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

#### 2. 运行错误
- **问题**: `ModuleNotFoundError`
- **解决**: 确保在项目根目录运行
  ```bash
  cd f:/python_code/AI Agent
  python backend/main.py
  ```

#### 3. 端口占用
- **问题**: 端口8000或8080被占用
- **解决**: 修改配置文件中的端口
  ```python
  # backend/config.py
  API_PORT = 8001  # 改为其他端口
  
  # web-frontend/vue.config.js
  module.exports = {
    devServer: {
      port: 8081  # 改为其他端口
    }
  }
  ```

#### 4. 前端编译错误
- **问题**: `npm run serve` 失败
- **解决**: 清除缓存重新安装
  ```bash
  cd web-frontend
  rm -rf node_modules package-lock.json
  npm install
  npm run serve
  ```

#### 5. WebSocket连接失败
- **问题**: 前端无法连接WebSocket
- **解决**: 检查后端WebSocket配置
  ```python
  # backend/main.py
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```

#### 6. 数据库连接错误
- **问题**: SQLite数据库锁定
- **解决**: 等待其他任务完成或重启服务
  ```bash
  # 检查数据库文件
  ls backend/*.db
  
  # 备份并重建数据库
  cp backend/tasks.db backend/tasks.db.backup
  rm backend/tasks.db
  ```

### 🛠️ 调试技巧

#### 1. 查看详细日志
```bash
# 后端调试
python backend/main.py --debug

# 前端调试
npm run serve -- --verbose

# 查看日志文件
tail -f logs/backend.log
tail -f logs/crawler.log
```

#### 2. 检查服务状态
```bash
# 检查后端服务
curl http://localhost:8000/health
curl http://localhost:8000/docs

# 检查前端服务
curl http://localhost:8080

# 检查WebSocket
websocat ws://localhost:8000/ws
```

#### 3. 数据检查
```bash
# 查看任务数据
ls data/tasks/
cat data/tasks/task_123.json | jq '.'

# 查看日志文件
ls logs/
grep ERROR logs/backend.log
```

#### 4. 性能监控
```bash
# 查看系统资源
htop

# 查看网络连接
netstat -an | grep 8000

# 查看进程状态
ps aux | grep python
```

### 🚨 错误代码对照表

| 错误代码 | 描述 | 解决方案 |
|---------|------|----------|
| 400 | 参数错误 | 检查请求参数格式和必填字段 |
| 404 | 任务不存在 | 确认任务ID是否正确 |
| 409 | 任务状态冲突 | 等待当前操作完成 |
| 500 | 服务器内部错误 | 查看后端日志获取详细信息 |
| 503 | 服务不可用 | 检查后端服务是否正常运行 |

### 📞 获取帮助

#### 1. 查看文档
- API文档: http://localhost:8000/docs
- 前端界面: http://localhost:8080
- 日志文件: logs/目录

#### 2. 报告问题
在报告问题时请提供：
- 错误信息和堆栈跟踪
- 操作系统和Python版本
- 复现步骤
- 相关配置文件
- 日志文件内容

## 最佳实践

### 🎯 使用建议

#### 1. 任务规划
- **分批处理**: 大量URL分批次处理，避免一次性加载
- **合理深度**: 根据需求设置爬取深度，避免无限循环
- **适当延迟**: 设置合理的请求延迟，尊重目标网站
- **URL过滤**: 使用正则表达式过滤无关链接

#### 2. 性能优化
- **并发控制**: 根据网络状况调整并发数（建议5-10）
- **内存管理**: 及时清理不需要的数据，避免内存泄漏
- **缓存利用**: 合理利用缓存机制，减少重复请求
- **数据库优化**: 定期清理数据库，建立适当索引

#### 3. 数据管理
- **定期清理**: 定期清理过期数据，释放存储空间
- **备份重要数据**: 重要爬取结果及时备份到外部存储
- **数据验证**: 爬取后进行数据质量检查和清洗
- **格式统一**: 保持数据格式一致性，便于后续处理

#### 4. 监控和告警
- **实时监控**: 使用Web界面或API监控任务状态
- **异常告警**: 设置错误阈值，超过时发送告警
- **性能监控**: 监控系统资源使用情况
- **日志分析**: 定期分析日志，发现潜在问题

### ⚠️ 注意事项

#### 1. 法律合规
- **robots.txt**: 遵守目标网站的robots.txt规则
- **隐私保护**: 不要爬取敏感或隐私数据
- **版权尊重**: 尊重内容版权，合理引用和使用
- **服务条款**: 遵守目标网站的服务条款

#### 2. 技术规范
- **User-Agent**: 设置合理的User-Agent标识爬虫身份
- **异常处理**: 完善异常处理机制，避免程序崩溃
- **安全更新**: 及时更新依赖库，修复安全漏洞
- **访问频率**: 控制访问频率，避免对目标网站造成负担

#### 3. 道德规范
- **资源保护**: 避免过度消耗目标网站资源
- **数据用途**: 明确数据使用目的，不做恶意用途
- **透明度**: 在可能的情况下告知网站管理员
- **合作共赢**: 考虑与网站建立合作关系

### 🚀 高级技巧

#### 1. 反爬虫应对
- **IP轮换**: 使用代理池轮换IP地址
- **请求伪装**: 模拟真实用户行为
- **验证码处理**: 集成验证码识别服务
- **动态页面**: 使用浏览器自动化工具处理JavaScript

#### 2. 数据质量保证
- **去重机制**: 实现URL和内容去重
- **数据清洗**: 自动清洗和标准化数据
- **完整性检查**: 验证数据字段完整性
- **时效性验证**: 检查数据是否过期

#### 3. 系统架构优化
- **分布式部署**: 多节点分布式爬取
- **负载均衡**: 合理分配爬取任务
- **容灾备份**: 建立数据和系统备份机制
- **扩展性设计**: 预留系统扩展接口

## 扩展功能

### 🔧 自定义开发

#### 1. 添加新的解析器
在 `crawler_agent/parsers/` 目录下创建新的解析器：

```python
from crawler_agent.core.base_parser import BaseParser

class MyCustomParser(BaseParser):
    def parse(self, url, content, **kwargs):
        # 自定义解析逻辑
        data = {
            'url': url,
            'title': self.extract_title(content),
            'content': self.extract_content(content),
            'timestamp': datetime.now().isoformat()
        }
        return data
    
    def extract_title(self, content):
        # 提取标题逻辑
        soup = BeautifulSoup(content, 'html.parser')
        title = soup.find('title')
        return title.get_text().strip() if title else ''
    
    def extract_content(self, content):
        # 提取内容逻辑
        soup = BeautifulSoup(content, 'html.parser')
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text().strip()
```

#### 2. 添加数据处理中间件
```python
from crawler_agent.core.base_middleware import BaseMiddleware

class DataCleaningMiddleware(BaseMiddleware):
    def process_data(self, data):
        # 数据清洗逻辑
        if isinstance(data, dict):
            # 清理空白字符
            for key, value in data.items():
                if isinstance(value, str):
                    data[key] = value.strip()
            
            # 数据验证
            if 'url' in data and not data['url'].startswith('http'):
                return None
                
        return data

class DataEnrichmentMiddleware(BaseMiddleware):
    def process_data(self, data):
        # 数据增强逻辑
        if isinstance(data, dict) and 'url' in data:
            # 添加域名信息
            from urllib.parse import urlparse
            domain = urlparse(data['url']).netloc
            data['domain'] = domain
            
            # 添加哈希值用于去重
            import hashlib
            content_hash = hashlib.md5(str(data).encode()).hexdigest()
            data['content_hash'] = content_hash
            
        return data
```

#### 3. 自定义存储后端
```python
from crawler_agent.core.base_storage import BaseStorage
import json
import os

class CustomJSONStorage(BaseStorage):
    def __init__(self, output_dir='./custom_data'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def save(self, data):
        # 自定义JSON存储逻辑
        filename = f"data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    def save_batch(self, data_list):
        # 批量存储
        filepaths = []
        for data in data_list:
            filepath = self.save(data)
            filepaths.append(filepath)
        return filepaths

class MongoStorage(BaseStorage):
    def __init__(self, connection_string, database='crawler', collection='data'):
        from pymongo import MongoClient
        self.client = MongoClient(connection_string)
        self.db = self.client[database]
        self.collection = self.db[collection]
    
    def save(self, data):
        # MongoDB存储逻辑
        result = self.collection.insert_one(data)
        return result.inserted_id
    
    def save_batch(self, data_list):
        if data_list:
            result = self.collection.insert_many(data_list)
            return result.inserted_ids
        return []
```

### 📦 插件系统

#### 1. 创建插件
```python
# my_crawler_plugin.py
from crawler_agent.core.base_plugin import BasePlugin

class AntiDetectionPlugin(BasePlugin):
    """反检测插件"""
    
    def __init__(self):
        self.name = "AntiDetection"
        self.version = "1.0.0"
    
    def before_request(self, url, headers):
        # 请求前处理
        # 随机User-Agent
        import random
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
        ]
        headers['User-Agent'] = random.choice(user_agents)
        
        # 添加随机延迟
        import time
        time.sleep(random.uniform(0.5, 2.0))
        
        return url, headers
    
    def after_response(self, url, response):
        # 响应后处理
        if response.status_code == 403:
            # 检测到反爬虫，等待更长时间
            import time
            time.sleep(random.uniform(5, 10))
        
        return response

class RateLimitPlugin(BasePlugin):
    """速率限制插件"""
    
    def __init__(self, requests_per_second=1):
        self.name = "RateLimit"
        self.requests_per_second = requests_per_second
        self.last_request_time = 0
    
    def before_request(self, url, headers):
        # 速率限制
        import time
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        min_interval = 1.0 / self.requests_per_second
        if time_since_last < min_interval:
            time.sleep(min_interval - time_since_last)
        
        self.last_request_time = time.time()
        return url, headers
```

#### 2. 安装和使用插件
```bash
# 安装插件
pip install my-crawler-plugin

# 或者在项目中直接使用
```

```python
from crawler_agent import IntelligentCrawler
from my_crawler_plugin import AntiDetectionPlugin, RateLimitPlugin

# 创建爬虫实例
crawler = IntelligentCrawler()

# 注册插件
crawler.register_plugin(AntiDetectionPlugin())
crawler.register_plugin(RateLimitPlugin(requests_per_second=2))

# 运行爬虫
await crawler.crawl("https://example.com")
```

### 🌐 第三方集成

#### 1. 与数据库集成
```python
# MySQL集成
import mysql.connector
from contextlib import contextmanager

class MySQLStorage:
    def __init__(self, host, user, password, database):
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database
        }
    
    @contextmanager
    def get_connection(self):
        conn = mysql.connector.connect(**self.config)
        try:
            yield conn
        finally:
            conn.close()
    
    def save_data(self, data):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
            INSERT INTO crawler_data (url, title, content, created_at)
            VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (
                data.get('url'),
                data.get('title'),
                data.get('content'),
                datetime.now()
            ))
            conn.commit()
            return cursor.lastrowid

# MongoDB集成
from pymongo import MongoClient

class MongoDBStorage:
    def __init__(self, connection_string, database='crawler'):
        self.client = MongoClient(connection_string)
        self.db = self.client[database]
    
    def save_data(self, data, collection='data'):
        result = self.db[collection].insert_one(data)
        return result.inserted_id
    
    def save_batch(self, data_list, collection='data'):
        if data_list:
            result = self.db[collection].insert_many(data_list)
            return result.inserted_ids
        return []

# Elasticsearch集成
from elasticsearch import Elasticsearch

class ElasticsearchStorage:
    def __init__(self, hosts, index='crawler_data'):
        self.es = Elasticsearch(hosts)
        self.index = index
    
    def save_data(self, data):
        result = self.es.index(index=self.index, body=data)
        return result['_id']
    
    def search_data(self, query):
        return self.es.search(index=self.index, body=query)
```

#### 2. 与消息队列集成
```python
# Redis队列集成
import redis
import json

class RedisQueue:
    def __init__(self, host='localhost', port=6379, db=0):
        self.redis_client = redis.Redis(host=host, port=port, db=db)
    
    def push_task(self, queue_name, task_data):
        self.redis_client.lpush(queue_name, json.dumps(task_data))
    
    def pop_task(self, queue_name):
        task_data = self.redis_client.brpop(queue_name, timeout=1)
        if task_data:
            return json.loads(task_data[1])
        return None

# RabbitMQ集成
import pika
import json

class RabbitMQQueue:
    def __init__(self, host='localhost'):
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=host)
        )
        self.channel = self.connection.channel()
    
    def publish_task(self, queue_name, task_data):
        self.channel.queue_declare(queue=queue_name, durable=True)
        self.channel.basic_publish(
            exchange='',
            routing_key=queue_name,
            body=json.dumps(task_data),
            properties=pika.BasicProperties(
                delivery_mode=2,  # make message persistent
            )
        )
    
    def consume_tasks(self, queue_name, callback):
        self.channel.queue_declare(queue=queue_name, durable=True)
        self.channel.basic_qos(prefetch_count=1)
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=callback
        )
        self.channel.start_consuming()

# Kafka集成
from kafka import KafkaProducer, KafkaConsumer
import json

class KafkaQueue:
    def __init__(self, bootstrap_servers=['localhost:9092']):
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        self.consumer = KafkaConsumer(
            bootstrap_servers=bootstrap_servers,
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
    
    def send_task(self, topic, task_data):
        self.producer.send(topic, value=task_data)
        self.producer.flush()
    
    def consume_tasks(self, topic, group_id='crawler-group'):
        self.consumer.subscribe([topic])
        for message in self.consumer:
            yield message.value
```

#### 3. 与云服务集成
```python
# AWS S3存储
import boto3
from botocore.exceptions import NoCredentialsError

class S3Storage:
    def __init__(self, bucket_name, region='us-east-1'):
        self.s3_client = boto3.client('s3', region_name=region)
        self.bucket_name = bucket_name
    
    def upload_data(self, key, data):
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(data),
                ContentType='application/json'
            )
            return f"s3://{self.bucket_name}/{key}"
        except NoCredentialsError:
            print("AWS credentials not available")
            return None

# 阿里云OSS集成
import oss2

class AliyunOSSStorage:
    def __init__(self, access_key_id, access_key_secret, endpoint, bucket_name):
        auth = oss2.Auth(access_key_id, access_key_secret)
        self.bucket = oss2.Bucket(auth, endpoint, bucket_name)
    
    def upload_data(self, key, data):
        result = self.bucket.put_object(key, json.dumps(data))
        return result.status == 200

# 腾讯云COS集成
from qcloud_cos import CosConfig, CosS3Client

class TencentCOSStorage:
    def __init__(self, secret_id, secret_key, region, bucket_name):
        config = CosConfig(Region=region, SecretId=secret_id, SecretKey=secret_key)
        self.client = CosS3Client(config)
        self.bucket_name = bucket_name
    
    def upload_data(self, key, data):
        response = self.client.put_object(
            Bucket=self.bucket_name,
            Body=json.dumps(data),
            Key=key,
            ContentType='application/json'
        )
        return response['ETag']
```

## 更新日志

### v2.0.0 (2025-10-15) 🎉
- 🌐 **全新Web界面**
  - 基于Vue.js的现代化前端界面
  - 可视化任务管理和实时监控
  - 支持拖拽配置和表单验证
  - 响应式设计，支持移动端
- ⚡ **完整API服务**
  - FastAPI构建的RESTful API
  - WebSocket实时通信支持
  - 标准化的接口文档
  - 支持跨域访问
- 📊 **实时监控系统**
  - 实时进度条和状态显示
  - WebSocket推送日志信息
  - 可视化图表展示统计数据
  - 性能指标实时监控
- 🔧 **增强用户体验**
  - 零配置启动，开箱即用
  - 直观的操作界面
  - 详细的状态反馈
  - 多方式使用支持（Web/API/命令行）

### v1.1.0 (2025-10-10)
- 🚀 **新增一键运行脚本**
  - `quick_start.bat` - 最简单的快速开始
  - `run_examples.bat` - GitHub示例运行
  - `run_all_examples.bat` - 交互式菜单选择
  - `run_examples.ps1` - PowerShell版本
- 📖 **完善使用文档**
  - 添加快速开始章节
  - 详细脚本文件说明
  - 交互式使用指南
- ⚡ **优化用户体验**
  - 零配置运行
  - 双击即可执行
  - 详细的脚本使用技巧

### v1.0.0 (2025-09-26)
- 基础爬虫功能
- 异步并发支持
- 数据存储和监控
- 配置文件支持

## 技术支持

如有问题，请查看日志文件或提交issue。

---

**注意**：请合理使用爬虫，遵守目标网站的robots.txt规则和服务条款。