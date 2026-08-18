"""
工具函数模块
"""

import re
import time
import random
import hashlib
import urllib.parse
from typing import Dict, List, Optional, Any, Union
from urllib.robotparser import RobotFileParser
import logging

logger = logging.getLogger(__name__)


def is_valid_url(url: str) -> bool:
    """
    验证URL是否有效
    
    Args:
        url: 要验证的URL
        
    Returns:
        是否有效
    """
    try:
        result = urllib.parse.urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def normalize_url(url: str, base_url: Optional[str] = None) -> str:
    """
    标准化URL
    
    Args:
        url: 要标准化的URL
        base_url: 基础URL（用于相对URL）
        
    Returns:
        标准化后的URL
    """
    try:
        # 如果是相对URL，转换为绝对URL
        if base_url and not urllib.parse.urlparse(url).netloc:
            url = urllib.parse.urljoin(base_url, url)
        
        # 解析URL
        parsed = urllib.parse.urlparse(url)
        
        # 移除片段标识符
        url = url.split('#')[0]
        
        # 移除跟踪参数
        tracking_params = [
            'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
            'fbclid', 'gclid', 'ref', 'source', 'campaign', 'sessionid'
        ]
        
        if '?' in url:
            base_url, params = url.split('?', 1)
            param_pairs = params.split('&')
            filtered_pairs = [
                pair for pair in param_pairs 
                if not any(pair.startswith(f"{param}=") for param in tracking_params)
            ]
            
            if filtered_pairs:
                url = f"{base_url}?{'&'.join(filtered_pairs)}"
            else:
                url = base_url
        
        return url
        
    except Exception as e:
        logger.error(f"URL标准化失败: {e}")
        return url


def get_domain(url: str) -> str:
    """
    获取URL的域名
    
    Args:
        url: URL
        
    Returns:
        域名
    """
    try:
        return urllib.parse.urlparse(url).netloc.lower()
    except Exception:
        return ""


def get_url_hash(url: str) -> str:
    """
    获取URL的哈希值
    
    Args:
        url: URL
        
    Returns:
        哈希值
    """
    return hashlib.md5(url.encode('utf-8')).hexdigest()


def get_content_hash(content: str) -> str:
    """
    获取内容的哈希值
    
    Args:
        content: 内容
        
    Returns:
        哈希值
    """
    return hashlib.md5(content.encode('utf-8')).hexdigest()


def random_delay(min_delay: float, max_delay: float) -> float:
    """
    生成随机延迟时间
    
    Args:
        min_delay: 最小延迟（秒）
        max_delay: 最大延迟（秒）
        
    Returns:
        延迟时间
    """
    return random.uniform(min_delay, max_delay)


def exponential_backoff(attempt: int, base_delay: float = 1.0, max_delay: float = 60.0) -> float:
    """
    指数退避延迟
    
    Args:
        attempt: 尝试次数
        base_delay: 基础延迟时间
        max_delay: 最大延迟时间
        
    Returns:
        延迟时间
    """
    delay = min(base_delay * (2 ** attempt), max_delay)
    return delay + random.uniform(0, delay * 0.1)  # 添加随机抖动


def clean_text(text: str) -> str:
    """
    清理文本内容
    
    Args:
        text: 原始文本
        
    Returns:
        清理后的文本
    """
    if not text:
        return ""
    
    # 移除前后空白
    text = text.strip()
    
    # 移除多余的空白字符
    text = re.sub(r'\s+', ' ', text)
    
    # 移除特殊字符（保留中文、英文、数字、基本标点）
    text = re.sub(r'[^\u4e00-\u9fa5\u3000-\u303f\uff00-\uffefa-zA-Z0-9\s.,!?;:()\[\]{}""''\-–—]', '', text)
    
    return text


def extract_emails(text: str) -> List[str]:
    """
    从文本中提取邮箱地址
    
    Args:
        text: 文本内容
        
    Returns:
        邮箱地址列表
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)


def extract_phone_numbers(text: str) -> List[str]:
    """
    从文本中提取电话号码
    
    Args:
        text: 文本内容
        
    Returns:
        电话号码列表
    """
    # 中国手机号码模式
    phone_pattern = r'1[3-9]\d{9}'
    return re.findall(phone_pattern, text)


def extract_urls(text: str) -> List[str]:
    """
    从文本中提取URL
    
    Args:
        text: 文本内容
        
    Returns:
        URL列表
    """
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text)


def is_robots_allowed(url: str, user_agent: str = "*") -> bool:
    """
    检查robots.txt是否允许访问
    
    Args:
        url: 要检查的URL
        user_agent: User-Agent
        
    Returns:
        是否允许访问
    """
    try:
        parsed_url = urllib.parse.urlparse(url)
        robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
        
        rp = RobotFileParser()
        rp.set_url(robots_url)
        rp.read()
        
        return rp.can_fetch(user_agent, url)
        
    except Exception as e:
        logger.debug(f"robots.txt检查失败: {e}")
        return True  # 如果无法获取robots.txt，默认允许访问


def rate_limit_check(domain: str, domain_stats: Dict[str, Any], 
                    max_requests: int = 100, time_window: int = 3600) -> bool:
    """
    检查是否超过速率限制
    
    Args:
        domain: 域名
        domain_stats: 域名统计信息
        max_requests: 最大请求数
        time_window: 时间窗口（秒）
        
    Returns:
        是否允许访问
    """
    current_time = time.time()
    
    if domain not in domain_stats:
        domain_stats[domain] = {
            'requests': [],
            'last_access': 0
        }
    
    stats = domain_stats[domain]
    
    # 清理过期的请求记录
    cutoff_time = current_time - time_window
    stats['requests'] = [req_time for req_time in stats['requests'] if req_time > cutoff_time]
    
    # 检查请求数是否超过限制
    if len(stats['requests']) >= max_requests:
        return False
    
    return True


def update_domain_stats(domain: str, domain_stats: Dict[str, Any]):
    """
    更新域名统计信息
    
    Args:
        domain: 域名
        domain_stats: 域名统计信息
    """
    current_time = time.time()
    
    if domain not in domain_stats:
        domain_stats[domain] = {
            'requests': [],
            'last_access': 0
        }
    
    stats = domain_stats[domain]
    stats['requests'].append(current_time)
    stats['last_access'] = current_time


def get_file_extension(url: str) -> str:
    """
    获取URL的文件扩展名
    
    Args:
        url: URL
        
    Returns:
        文件扩展名
    """
    try:
        parsed = urllib.parse.urlparse(url)
        path = parsed.path.lower()
        
        if '.' in path:
            return path.split('.')[-1]
        
        return ""
        
    except Exception:
        return ""


def is_binary_content(content_type: str) -> bool:
    """
    判断是否为二进制内容
    
    Args:
        content_type: 内容类型
        
    Returns:
        是否为二进制内容
    """
    binary_types = [
        'image/', 'video/', 'audio/', 'application/pdf',
        'application/zip', 'application/x-zip', 'application/x-rar',
        'application/octet-stream', 'application/vnd.', 'application/msword',
        'application/vnd.ms-excel', 'application/vnd.ms-powerpoint'
    ]
    
    content_type = content_type.lower()
    return any(content_type.startswith(binary_type) for binary_type in binary_types)


def safe_filename(filename: str) -> str:
    """
    生成安全的文件名
    
    Args:
        filename: 原始文件名
        
    Returns:
        安全的文件名
    """
    # 移除或替换不安全的字符
    safe_chars = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # 限制长度
    if len(safe_chars) > 200:
        safe_chars = safe_chars[:200]
    
    # 确保不为空
    if not safe_chars:
        safe_chars = "unnamed"
    
    return safe_chars


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    将列表分割成指定大小的块
    
    Args:
        lst: 原始列表
        chunk_size: 块大小
        
    Returns:
        分割后的列表
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def truncate_text(text: str, max_length: int = 100) -> str:
    """
    截断文本到指定长度
    
    Args:
        text: 原始文本
        max_length: 最大长度
        
    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."


def parse_content_disposition(content_disposition: str) -> Dict[str, str]:
    """
    解析Content-Disposition头
    
    Args:
        content_disposition: Content-Disposition头值
        
    Returns:
        解析结果
    """
    result = {}
    
    if not content_disposition:
        return result
    
    parts = content_disposition.split(';')
    for part in parts:
        part = part.strip()
        if '=' in part:
            key, value = part.split('=', 1)
            key = key.strip()
            value = value.strip().strip('"')
            result[key] = value
    
    return result