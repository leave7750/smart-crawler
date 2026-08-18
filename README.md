# 爬虫智能体系统

一个功能强大、高度可配置的智能网络爬虫系统，支持异步处理、智能调度和全面的监控功能。

## 功能特性

### 🚀 核心功能
- **异步处理**: 基于asyncio的高性能异步爬虫
- **智能调度**: 自适应延迟、域名访问控制
- **多格式支持**: HTML、JSON、XML内容解析
- **数据存储**: 支持文件存储（JSON/CSV/JSONL）和MongoDB
- **全面监控**: 实时性能监控、资源使用监控
- **灵活配置**: 支持多种预设配置和自定义配置

### 🛠️ 高级特性
- **URL管理**: 智能URL队列、访问去重、黑名单过滤
- **内容解析**: 自动内容类型检测、结构化数据提取
- **数据处理**: 数据清洗、重复检测、元数据提取
- **错误处理**: 智能重试机制、错误分类处理
- **日志系统**: 多级别日志、文件轮换、错误追踪

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 基础使用

```python
import asyncio
from crawler_agent.core.agent import CrawlerAgent
from crawler_agent.config.config import get_default_config

async def main():
    # 获取默认配置
    config = get_default_config()
    
    # 设置起始URL
    config['crawler']['start_urls'] = ['https://example.com']
    config['crawler']['allowed_domains'] = ['example.com']
    config['crawler']['max_pages'] = 10
    
    # 创建爬虫智能体
    agent = CrawlerAgent(config)
    
    # 启动爬虫
    await agent.start()
    await agent.wait_until_complete()
    
    # 查看统计信息
    agent.print_stats()

# 运行爬虫
asyncio.run(main())
```

### 使用示例

运行基础爬虫示例：
```bash
python examples/examples.py basic
```

运行新闻爬虫示例：
```bash
python examples/examples.py news
```

运行电商爬虫示例：
```bash
python examples/examples.py ecommerce
```

## 配置选项

### 基础配置
```python
config = {
    'name': '智能爬虫',
    'concurrency': {
        'max_workers': 10,          # 最大工作线程数
        'delay_range': [1, 3],      # 随机延迟范围
        'domain_delay': 1.0,        # 域名访问延迟
    },
    'crawler': {
        'start_urls': [],           # 起始URL列表
        'allowed_domains': [],      # 允许的域名
        'max_pages': 100,           # 最大页面数
        'max_depth': 3,             # 最大爬取深度
    }
}
```

### 存储配置
```python
config['storage'] = {
    'type': 'file',                 # 存储类型: file, mongodb
    'file': {
        'path': './data',           # 存储路径
        'format': 'json',           # 文件格式: json, csv, jsonl
        'buffer_size': 100,         # 缓冲区大小
    }
}
```

## 预设配置

### 新闻爬虫配置
```python
from crawler_agent.config.config import get_config_for_news

config = get_config_for_news()
config['crawler']['start_urls'] = ['https://news.example.com']
```

### 电商爬虫配置
```python
from crawler_agent.config.config import get_config_for_ecommerce

config = get_config_for_ecommerce()
config['crawler']['start_urls'] = ['https://shop.example.com']
```

### 研究爬虫配置
```python
from crawler_agent.config.config import get_config_for_research

config = get_config_for_research()
config['crawler']['start_urls'] = ['https://research.example.com']
```

## 监控和日志

### 性能监控
系统提供全面的性能监控功能：
- 请求成功率统计
- 响应时间监控
- 下载速度统计
- 资源使用监控

### 日志配置
```python
from crawler_agent.monitoring.logging_config import setup_logging

# 设置日志
setup_logging()

# 或使用自定义配置
setup_logging({
    'level': 'DEBUG',
    'console_level': 'INFO',
    'file_level': 'DEBUG'
})
```

## 高级用法

### 自定义数据处理器
```python
from crawler_agent.storage.data_processor import DataProcessor

# 创建自定义数据处理器
processor = DataProcessor({
    'remove_duplicates': True,
    'normalize_urls': True,
    'min_content_length': 500
})

# 处理数据
processed_data = processor.process_data(raw_data)
```

### 自定义解析器
```python
from crawler_agent.parsers.parser_manager import ParserManager

# 创建自定义解析器
parser = ParserManager({
    'content_types': ['text/html'],
    'custom_selectors': {
        'title': 'h1, .title',
        'content': 'article, .content'
    }
})

# 解析内容
parsed_data = parser.parse_response(response)
```

## 项目结构

```
crawler_agent/
├── core/
│   └── agent.py              # 核心爬虫智能体
├── managers/
│   ├── url_manager.py        # URL管理器
│   ├── download_manager.py   # 下载管理器
│   └── parser_manager.py     # 解析管理器
├── storage/
│   ├── storage_manager.py    # 存储管理器
│   └── data_processor.py     # 数据处理器
├── monitoring/
│   ├── monitor.py            # 系统监控器
│   └── logging_config.py     # 日志配置
├── config/
│   └── config.py             # 配置文件
├── utils/
│   ├── __init__.py
│   └── helpers.py            # 工具函数
└── __init__.py
```

## 依赖要求

- Python 3.7+
- aiohttp>=3.8.0
- beautifulsoup4>=4.9.0
- lxml>=4.6.0
- pymongo>=4.0.0 (可选，用于MongoDB存储)
- psutil>=5.8.0 (可选，用于资源监控)

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 联系方式

如有问题或建议，请通过GitHub Issue联系。