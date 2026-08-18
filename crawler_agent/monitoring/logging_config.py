"""
日志配置模块
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any


def setup_logging(log_level: str = 'INFO'):
    """
    设置日志配置
    
    Args:
        log_level: 日志级别字符串
    """
    # 创建日志目录
    log_dir = Path('logs')
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 使用默认配置
    config = get_default_logging_config()
    config['level'] = log_level
    
    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, config.get('level', 'INFO')))
    
    # 清除现有的处理器
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # 创建格式化器
    formatter = logging.Formatter(
        fmt=config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
        datefmt=config.get('date_format', '%Y-%m-%d %H:%M:%S')
    )
    
    # 控制台处理器
    if config.get('console_enabled', True):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, config.get('console_level', 'INFO')))
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
    
    # 文件处理器
    if config.get('file_enabled', True):
        log_file = log_dir / config.get('log_file', 'crawler.log')
        
        # 轮换文件处理器
        max_bytes = config.get('max_bytes', 10 * 1024 * 1024)  # 10MB
        backup_count = config.get('backup_count', 5)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, config.get('file_level', 'DEBUG')))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # 错误日志文件处理器
    if config.get('error_file_enabled', True):
        error_log_file = log_dir / config.get('error_log_file', 'crawler_errors.log')
        
        error_handler = logging.handlers.RotatingFileHandler(
            error_log_file,
            maxBytes=config.get('error_max_bytes', 10 * 1024 * 1024),
            backupCount=config.get('error_backup_count', 5),
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(formatter)
        root_logger.addHandler(error_handler)
    
    # 设置第三方库的日志级别
    third_party_configs = config.get('third_party', {})
    for logger_name, level in third_party_configs.items():
        logger = logging.getLogger(logger_name)
        logger.setLevel(getattr(logging, level))
    
    logging.getLogger(__name__).info("日志配置完成")


def get_default_logging_config() -> Dict[str, Any]:
    """获取默认日志配置"""
    return {
        'level': 'INFO',
        'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        'date_format': '%Y-%m-%d %H:%M:%S',
        'log_dir': 'logs',
        
        # 控制台配置
        'console_enabled': True,
        'console_level': 'INFO',
        
        # 文件配置
        'file_enabled': True,
        'file_level': 'DEBUG',
        'log_file': 'crawler.log',
        'max_bytes': 10 * 1024 * 1024,  # 10MB
        'backup_count': 5,
        
        # 错误日志文件配置
        'error_file_enabled': True,
        'error_log_file': 'crawler_errors.log',
        'error_max_bytes': 10 * 1024 * 1024,  # 10MB
        'error_backup_count': 5,
        
        # 第三方库日志级别
        'third_party': {
            'urllib3': 'WARNING',
            'requests': 'WARNING',
            'aiohttp': 'WARNING',
            'asyncio': 'WARNING',
            'motor': 'WARNING'
        }
    }


def get_logging_config_for_debug() -> Dict[str, Any]:
    """获取调试模式的日志配置"""
    config = get_default_logging_config()
    config.update({
        'level': 'DEBUG',
        'console_level': 'DEBUG',
        'file_level': 'DEBUG',
        'third_party': {
            'urllib3': 'DEBUG',
            'requests': 'DEBUG',
            'aiohttp': 'DEBUG',
            'asyncio': 'DEBUG',
            'motor': 'DEBUG'
        }
    })
    return config


def get_logging_config_for_production() -> Dict[str, Any]:
    """获取生产环境的日志配置"""
    config = get_default_logging_config()
    config.update({
        'level': 'WARNING',
        'console_level': 'WARNING',
        'file_level': 'INFO',
        'max_bytes': 50 * 1024 * 1024,  # 50MB
        'backup_count': 10,
        'third_party': {
            'urllib3': 'ERROR',
            'requests': 'ERROR',
            'aiohttp': 'ERROR',
            'asyncio': 'ERROR',
            'motor': 'ERROR'
        }
    })
    return config