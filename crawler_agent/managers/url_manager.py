"""
URL管理器 - 负责URL队列管理和访问控制
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse
from collections import defaultdict
import hashlib


class URLManager:
    """URL管理器类"""
    
    def __init__(self, config: Dict):
        """
        初始化URL管理器
        
        Args:
            config: 解析配置
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # URL队列 - 优先级队列
        self.url_queue = asyncio.PriorityQueue()
        
        # 已访问URL集合
        self.visited_urls: Set[str] = set()
        
        # 域名延迟控制
        self.domain_delay: Dict[str, float] = defaultdict(lambda: 1.0)
        self.domain_last_access: Dict[str, float] = {}
        
        # URL元数据存储
        self.url_metadata: Dict[str, Dict] = {}
        
        # 链接提取配置
        self.link_config = config.get('link_extraction', {})
        self.allowed_domains = set(self.link_config.get('allowed_domains', []))
        self.follow_external = self.link_config.get('follow_external', False)
        
        self.logger.info("URL管理器初始化完成")
    
    async def add_url(self, url: str, priority: int = 1, depth: int = 0, 
                     metadata: Optional[Dict] = None) -> bool:
        """
        添加URL到队列
        
        Args:
            url: URL地址
            priority: 优先级 (数字越小优先级越高)
            depth: 爬取深度
            metadata: 元数据
            
        Returns:
            是否成功添加
        """
        try:
            # 标准化URL
            normalized_url = self._normalize_url(url)
            if not normalized_url:
                return False
            
            # 检查是否已经访问过
            if normalized_url in self.visited_urls:
                self.logger.debug(f"URL已访问过: {normalized_url}")
                return False
            
            # 检查域名限制
            if not self._is_allowed_domain(normalized_url):
                self.logger.debug(f"域名不允许: {normalized_url}")
                return False
            
            # 检查URL格式
            if not self._is_valid_url(normalized_url):
                self.logger.debug(f"URL格式无效: {normalized_url}")
                return False
            
            # 创建队列项 (优先级, URL, 深度)
            queue_item = (priority, normalized_url, depth)
            
            # 存储元数据
            self.url_metadata[normalized_url] = {
                'original_url': url,
                'priority': priority,
                'depth': depth,
                'added_time': time.time(),
                'metadata': metadata or {}
            }
            
            # 添加到队列
            await self.url_queue.put(queue_item)
            
            self.logger.debug(f"添加URL到队列: {normalized_url} (优先级: {priority}, 深度: {depth})")
            return True
            
        except Exception as e:
            self.logger.error(f"添加URL失败 {url}: {e}")
            return False
    
    async def get_next_url(self) -> Optional[Tuple[str, int, int]]:
        """
        获取下一个待爬取URL
        
        Returns:
            (URL, 优先级, 深度) 或 None
        """
        try:
            # 等待队列中的URL
            if self.url_queue.empty():
                return None
            
            # 获取队列项 - 使用非阻塞方式获取
            try:
                priority, url, depth = self.url_queue.get_nowait()
            except asyncio.QueueEmpty:
                return None
            
            # 检查域名访问延迟
            domain = self._get_domain(url)
            current_time = time.time()
            last_access = self.domain_last_access.get(domain, 0)
            delay = self.domain_delay[domain]
            
            # 如果还未到访问时间，等待
            wait_time = last_access + delay - current_time
            if wait_time > 0:
                await asyncio.sleep(wait_time)
            
            # 更新访问时间
            self.domain_last_access[domain] = time.time()
            
            # 标记为已访问
            self.visited_urls.add(url)
            
            self.logger.debug(f"获取下一个URL: {url} (优先级: {priority}, 深度: {depth})")
            return url, priority, depth
            
        except Exception as e:
            self.logger.error(f"获取下一个URL失败: {e}")
            return None
    
    def should_crawl(self, url: str) -> bool:
        """
        判断URL是否应该爬取
        
        Args:
            url: URL地址
            
        Returns:
            是否应该爬取
        """
        try:
            normalized_url = self._normalize_url(url)
            if not normalized_url:
                return False
            
            # 检查是否已访问
            if normalized_url in self.visited_urls:
                return False
            
            # 检查域名限制
            if not self._is_allowed_domain(normalized_url):
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"判断URL是否应该爬取失败 {url}: {e}")
            return False
    
    def _normalize_url(self, url: str) -> Optional[str]:
        """
        标准化URL
        
        Args:
            url: 原始URL
            
        Returns:
            标准化后的URL或None
        """
        try:
            # 去除空白字符
            url = url.strip()
            
            # 检查URL是否为空
            if not url:
                return None
            
            # 解析URL
            parsed = urlparse(url)
            
            # 检查协议
            if not parsed.scheme:
                # 如果没有协议，添加http://
                url = 'http://' + url
                parsed = urlparse(url)
            
            # 只接受http和https协议
            if parsed.scheme not in ['http', 'https']:
                return None
            
            # 重建标准化URL
            normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            
            # 如果有查询参数，保留
            if parsed.query:
                normalized += f"?{parsed.query}"
            
            return normalized
            
        except Exception as e:
            self.logger.error(f"URL标准化失败 {url}: {e}")
            return None
    
    def _is_valid_url(self, url: str) -> bool:
        """
        检查URL格式是否有效
        
        Args:
            url: URL地址
            
        Returns:
            是否有效
        """
        try:
            parsed = urlparse(url)
            
            # 必须有协议和域名
            if not parsed.scheme or not parsed.netloc:
                return False
            
            # 域名不能太短
            if len(parsed.netloc) < 3:
                return False
            
            # 不能是IP地址（可选检查）
            # if self._is_ip_address(parsed.netloc):
            #     return False
            
            return True
            
        except Exception:
            return False
    
    def _is_allowed_domain(self, url: str) -> bool:
        """
        检查域名是否允许访问
        
        Args:
            url: URL地址
            
        Returns:
            是否允许
        """
        try:
            # 如果没有设置允许的域名，允许所有
            if not self.allowed_domains:
                return True
            
            domain = self._get_domain(url)
            
            # 检查是否在允许的域名列表中
            return domain in self.allowed_domains
            
        except Exception:
            return False
    
    def _get_domain(self, url: str) -> str:
        """获取URL的域名"""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except Exception:
            return ""
    
    def get_queue_size(self) -> int:
        """获取队列大小"""
        return self.url_queue.qsize()
    
    def get_visited_count(self) -> int:
        """获取已访问URL数量"""
        return len(self.visited_urls)
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            'queue_size': self.get_queue_size(),
            'visited_count': self.get_visited_count(),
            'domain_delays': dict(self.domain_delay),
            'allowed_domains': list(self.allowed_domains),
            'follow_external': self.follow_external
        }