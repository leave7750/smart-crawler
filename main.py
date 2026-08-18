#!/usr/bin/env python3
"""
智能爬虫代理系统主入口文件
"""

import asyncio
import argparse
import yaml
import logging
from pathlib import Path
from crawler_agent.core.agent import CrawlerAgent
from crawler_agent.monitoring.logging_config import setup_logging

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='智能爬虫代理系统')
    parser.add_argument('--config', type=str, help='配置文件路径')
    parser.add_argument('--urls', nargs='+', required=True, help='起始URL列表')
    parser.add_argument('--max-pages', type=int, default=100, help='最大爬取页面数')
    parser.add_argument('--workers', type=int, default=5, help='工作线程数')
    parser.add_argument('--delay', type=float, nargs=2, default=[1, 3], 
                       help='延迟范围 (最小 最大)')
    parser.add_argument('--output', type=str, default='output', help='输出目录')
    parser.add_argument('--format', type=str, default='json', 
                       choices=['json', 'csv', 'jsonl'], help='输出格式')
    parser.add_argument('--log-level', type=str, default='INFO', 
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'])
    parser.add_argument('--timeout', type=int, default=30, help='请求超时时间')
    parser.add_argument('--retries', type=int, default=3, help='重试次数')
    
    args = parser.parse_args()
    
    # 设置日志
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    try:
        # 加载配置
        config_path = Path(args.config) if args.config else None
        if config_path and config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
        else:
            if args.config:
                logger.warning(f"配置文件 {args.config} 不存在，使用默认配置")
            config = get_default_config()
        
        # 使用命令行参数覆盖默认配置
        config['start_urls'] = args.urls
        config['max_pages'] = args.max_pages
        config['workers'] = args.workers
        config['delay_range'] = args.delay
        config['output_dir'] = args.output
        config['output_format'] = args.format
        config['request_timeout'] = args.timeout
        config['max_retries'] = args.retries
        
        # 创建爬虫智能体
        agent = CrawlerAgent(config)
        
        # 启动爬虫
        logger.info("启动爬虫智能体...")
        await agent.start()
        
        # 获取结果
        results = await agent.get_results()
        logger.info(f"爬取完成，共获取 {len(results)} 条数据")
        
    except Exception as e:
        logger.error(f"爬虫执行失败: {e}")
        raise

def get_default_config():
    """获取默认配置"""
    return {
        'start_urls': ['https://example.com'],
        'max_pages': 100,
        'max_depth': 3,
        'workers': 5,
        'delay_range': [1, 3],
        'request_timeout': 30,
        'max_retries': 3,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'respect_robots_txt': True,
        'output_dir': 'output',
        'output_format': 'json',
        'save_interval': 100,
        'min_content_length': 50,
        'required_keywords': [],
        'allowed_domains': [],
        'excluded_domains': [],
        'mongodb': {
            'enabled': False,
            'host': 'localhost',
            'port': 27017,
            'database': 'web_crawler',
            'collection': 'pages'
        }
    }

if __name__ == '__main__':
    asyncio.run(main())