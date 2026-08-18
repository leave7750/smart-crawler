# 爬虫智能体包初始化文件

__version__ = "1.0.0"
__author__ = "AI Agent Team"
__description__ = "智能网络爬虫系统"

from .core.agent import CrawlerAgent
from .config.config import (
    get_default_config,
    get_config_for_news,
    get_config_for_ecommerce,
    get_config_for_research
)
from .monitoring.logging_config import setup_logging

__all__ = [
    'CrawlerAgent',
    'get_default_config',
    'get_config_for_news',
    'get_config_for_ecommerce',
    'get_config_for_research',
    'setup_logging'
]