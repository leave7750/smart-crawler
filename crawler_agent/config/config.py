"""
爬虫智能体配置文件
"""

import os
from typing import Dict, Any, List


def get_default_config() -> Dict[str, Any]:
    """获取默认配置"""
    return {
        # 基础配置
        'name': '智能爬虫',
        'version': '1.0.0',
        'description': '智能爬虫系统',
        
        # 并发配置
        'concurrency': {
            'max_workers': 10,          # 最大工作线程数
            'max_queue_size': 1000,     # 最大队列大小
            'delay_range': [1, 3],      # 随机延迟范围（秒）
            'domain_delay': 1.0,        # 域名访问延迟（秒）
            'adaptive_delay': True,     # 自适应延迟
        },
        
        # URL管理配置
        'url_manager': {
            'max_depth': 3,             # 最大爬取深度
            'max_urls_per_domain': 1000, # 每个域名最大URL数
            'respect_robots_txt': True,   # 遵守robots.txt
            'follow_redirects': True,     # 跟随重定向
            'url_blacklist': [           # URL黑名单
                '.*\\.(pdf|doc|docx|xls|xlsx|ppt|pptx)$',
                '.*\\.(jpg|jpeg|png|gif|bmp|svg)$',
                '.*\\.(mp3|mp4|avi|mov|wmv)$',
                '.*\\.(zip|rar|tar|gz)$',
            ],
            'url_whitelist': [],         # URL白名单（空表示允许所有）
            'priority_domains': [],      # 优先域名列表
        },
        
        # 下载配置
        'download_manager': {
            'timeout': 30,              # 请求超时时间（秒）
            'max_retries': 3,           # 最大重试次数
            'retry_delay': 2,           # 重试延迟（秒）
            'user_agents': [            # User-Agent列表
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            ],
            'headers': {                 # 默认请求头
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            'proxies': [],              # 代理列表
            'verify_ssl': True,         # SSL验证
        },
        
        # 解析配置
        'parser_manager': {
            'content_types': [         # 支持的内容类型
                'text/html',
                'application/json',
                'text/xml',
                'application/xml',
            ],
            'min_content_length': 100,   # 最小内容长度
            'max_content_length': 50000, # 最大内容长度
            'extract_links': True,      # 提取链接
            'extract_images': True,     # 提取图片
            'extract_tables': True,     # 提取表格
            'custom_selectors': {},     # 自定义选择器
        },
        
        # 数据处理配置
        'data_processor': {
            'remove_duplicates': True,   # 移除重复数据
            'normalize_urls': True,      # 标准化URL
            'extract_metadata': True,    # 提取元数据
            'min_content_length': 100,  # 最小内容长度
            'max_content_length': 50000, # 最大内容长度
        },
        
        # 存储配置
        'storage': {
            'type': 'file',             # 存储类型: file, mongodb
            'file': {
                'path': './data',       # 文件存储路径
                'format': 'json',       # 文件格式: json, csv, jsonl
                'prefix': 'crawler_data', # 文件名前缀
                'buffer_size': 100,    # 缓冲区大小
            },
            'mongodb': {
                'host': 'localhost',    # MongoDB主机
                'port': 27017,          # MongoDB端口
                'database': 'crawler_data', # 数据库名
                'collection': 'pages',  # 集合名
                'username': '',         # 用户名
                'password': '',         # 密码
            }
        },
        
        # 监控配置
        'monitoring': {
            'enabled': True,             # 启用监控
            'export_interval': 300,     # 导出间隔（秒）
            'export_path': './monitoring', # 导出路径
            'max_history': 10000,      # 最大历史记录数
            'window_size': 100,        # 滑动窗口大小
            'resource_check_interval': 60, # 资源检查间隔（秒）
        },
        
        # 日志配置
        'logging': {
            'level': 'INFO',           # 日志级别
            'log_dir': 'logs',         # 日志目录
            'console_enabled': True,   # 启用控制台输出
            'console_level': 'INFO',   # 控制台日志级别
            'file_enabled': True,      # 启用文件输出
            'file_level': 'DEBUG',     # 文件日志级别
            'max_bytes': 10 * 1024 * 1024, # 日志文件最大大小（10MB）
            'backup_count': 5,         # 日志文件备份数量
        },
        
        # 爬虫行为配置
        'crawler': {
            'start_urls': [],          # 起始URL列表
            'allowed_domains': [],     # 允许的域名列表
            'follow_external_links': False, # 跟踪外部链接
            'max_pages': 0,            # 最大页面数（0表示无限制）
            'max_duration': 0,         # 最大运行时间（秒，0表示无限制）
            'respect_crawl_delay': True, # 遵守爬取延迟
        }
    }


def get_config_for_news() -> Dict[str, Any]:
    """获取新闻爬虫配置"""
    config = get_default_config()
    config.update({
        'name': '新闻爬虫',
        'url_manager': {
            'max_depth': 2,
            'max_urls_per_domain': 500,
            'url_blacklist': [
                '.*\\.(pdf|doc|docx|xls|xlsx|ppt|pptx)$',
                '.*\\.(jpg|jpeg|png|gif|bmp|svg|ico)$',
                '.*\\.(mp3|mp4|avi|mov|wmv|flv)$',
                '.*\\.(zip|rar|tar|gz|7z)$',
                '.*comment.*',
                '.*login.*',
                '.*register.*',
            ],
        },
        'parser_manager': {
            'content_types': ['text/html'],
            'extract_links': True,
            'extract_images': False,
            'extract_tables': False,
            'custom_selectors': {
                'title': 'h1, .title, .headline',
                'content': 'article, .article, .content, .post-content',
                'author': '.author, .byline, [rel="author"]',
                'publish_date': '.date, .time, .publish-date',
            }
        },
        'data_processor': {
            'remove_duplicates': True,
            'normalize_urls': True,
            'extract_metadata': True,
            'min_content_length': 500,
            'max_content_length': 30000,
        }
    })
    return config


def get_config_for_ecommerce() -> Dict[str, Any]:
    """获取电商爬虫配置"""
    config = get_default_config()
    config.update({
        'name': '电商爬虫',
        'concurrency': {
            'max_workers': 5,
            'delay_range': [2, 5],
            'domain_delay': 2.0,
        },
        'url_manager': {
            'max_depth': 3,
            'max_urls_per_domain': 200,
            'url_blacklist': [
                '.*comment.*',
                '.*review.*',
                '.*cart.*',
                '.*checkout.*',
                '.*login.*',
                '.*register.*',
            ],
        },
        'parser_manager': {
            'content_types': ['text/html'],
            'extract_links': True,
            'extract_images': True,
            'extract_tables': False,
            'custom_selectors': {
                'product_name': '.product-name, .product-title, h1',
                'price': '.price, .product-price, [class*="price"]',
                'description': '.description, .product-description',
                'images': '.product-image img, .gallery img',
                'specifications': '.specifications, .product-specs',
            }
        },
        'download_manager': {
            'timeout': 45,
            'max_retries': 5,
            'retry_delay': 3,
        }
    })
    return config


def get_config_for_research() -> Dict[str, Any]:
    """获取研究爬虫配置"""
    config = get_default_config()
    config.update({
        'name': '研究爬虫',
        'concurrency': {
            'max_workers': 3,
            'delay_range': [3, 7],
            'domain_delay': 3.0,
        },
        'url_manager': {
            'max_depth': 4,
            'max_urls_per_domain': 2000,
            'respect_robots_txt': True,
        },
        'parser_manager': {
            'content_types': ['text/html', 'application/json', 'text/xml', 'application/xml'],
            'extract_links': True,
            'extract_images': False,
            'extract_tables': True,
            'min_content_length': 1000,
            'max_content_length': 100000,
        },
        'data_processor': {
            'remove_duplicates': True,
            'normalize_urls': True,
            'extract_metadata': True,
            'min_content_length': 1000,
            'max_content_length': 100000,
        },
        'download_manager': {
            'timeout': 60,
            'max_retries': 10,
            'retry_delay': 5,
        },
        'monitoring': {
            'enabled': True,
            'export_interval': 600,
            'resource_check_interval': 120,
        }
    })
    return config


def save_config(config: Dict[str, Any], filepath: str):
    """保存配置到文件"""
    import json
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def load_config(filepath: str) -> Dict[str, Any]:
    """从文件加载配置"""
    import json
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def create_config_file(filepath: str, config_type: str = 'default'):
    """创建配置文件"""
    if config_type == 'news':
        config = get_config_for_news()
    elif config_type == 'ecommerce':
        config = get_config_for_ecommerce()
    elif config_type == 'research':
        config = get_config_for_research()
    else:
        config = get_default_config()
    
    save_config(config, filepath)
    return config