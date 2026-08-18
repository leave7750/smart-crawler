"""
下载管理器 - 负责页面下载和请求管理
"""

import asyncio
import logging
import random
import time
from typing import Dict, Optional, Any
from urllib.parse import urlparse
import aiohttp
import requests
from fake_useragent import UserAgent
from dataclasses import dataclass


@dataclass
class DownloadResponse:
    """自定义响应对象"""
    url: str
    status: int
    headers: Dict[str, str]
    text: str
    content: bytes


class DownloadManager:
    """下载管理器类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化下载管理器
        
        Args:
            config: 请求配置
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 会话配置
        self.timeout = config.get('timeout', 30)
        self.max_retries = config.get('retry_times', 3)
        self.delay_range = config.get('delay_range', [1, 3])
        
        # 请求头配置
        self.default_headers = config.get('default_headers', {})
        self.use_random_ua = config.get('use_random_ua', True)
        
        # 代理配置
        self.use_proxy = config.get('use_proxy', False)
        self.proxy_list = config.get('proxy_list', [])
        
        # 并发控制
        self.max_concurrent = config.get('max_concurrent', 10)
        self.semaphore = asyncio.Semaphore(self.max_concurrent)
        
        # 会话管理
        self.session = None
        self.ua_generator = UserAgent() if self.use_random_ua else None
        
        # 统计信息
        self.download_count = 0
        self.success_count = 0
        self.failure_count = 0
        
        # 域名延迟管理
        self.domain_delay: Dict[str, float] = {}
        
        self.logger.info("下载管理器初始化完成")
    
    async def setup_session(self):
        """设置HTTP会话"""
        if self.session is None:
            connector = aiohttp.TCPConnector(
                limit=self.max_concurrent,
                limit_per_host=5,
                ttl_dns_cache=300,
                use_dns_cache=True,
            )
            
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers=self._get_default_headers(),
                trust_env=True
            )
            
            self.logger.debug("HTTP会话创建完成")
    
    async def download(self, url: str, **kwargs) -> Optional[DownloadResponse]:
        """
        下载页面内容
        
        Args:
            url: URL地址
            **kwargs: 额外参数
            
        Returns:
            响应对象或None
        """
        async with self.semaphore:
            return await self._download_with_retry(url, **kwargs)
    
    async def _download_with_retry(self, url: str, **kwargs) -> Optional[DownloadResponse]:
        """带重试的下载"""
        for attempt in range(self.max_retries + 1):
            try:
                # 添加随机延迟
                await self._add_delay()
                
                # 执行下载
                response = await self._do_download(url, **kwargs)
                
                if response and response.status == 200:
                    self.success_count += 1
                    self.logger.debug(f"下载成功: {url} (状态码: {response.status})")
                    return response
                else:
                    self.failure_count += 1
                    status = response.status if response else '无响应'
                    self.logger.warning(f"下载失败: {url} (状态码: {status}, 尝试: {attempt + 1})")
                    
                    if response:
                        response.close()
                    
                    if attempt < self.max_retries:
                        await asyncio.sleep(2 ** attempt)  # 指数退避
                        
            except Exception as e:
                self.failure_count += 1
                self.logger.error(f"下载异常: {url} (错误: {e}, 尝试: {attempt + 1})")
                
                if attempt < self.max_retries:
                    await asyncio.sleep(2 ** attempt)
        
        self.logger.error(f"下载最终失败: {url} (尝试次数: {self.max_retries + 1})")
        return None
    
    async def _do_download(self, url: str, **kwargs) -> Optional[DownloadResponse]:
        """执行实际下载"""
        if self.session is None:
            await self.setup_session()
        
        # 准备请求参数
        headers = self._prepare_headers(kwargs.get('headers', {}))
        proxy = self._get_proxy() if self.use_proxy else None
        
        # 记录开始时间
        start_time = time.time()
        
        try:
            async with self.session.get(
                url,
                headers=headers,
                proxy=proxy,
                ssl=False,  # 忽略SSL验证
                allow_redirects=True,
                max_redirects=10
            ) as response:
                # 记录响应时间
                response_time = time.time() - start_time
                
                # 更新统计
                self.download_count += 1
                
                # 记录下载信息
                self.logger.debug(
                    f"下载请求: {url} "
                    f"(状态码: {response.status}, "
                    f"响应时间: {response_time:.2f}s, "
                    f"大小: {response.content_length or 0} bytes)"
                )
                
                # 读取响应内容
                text = await response.text()
                content = await response.read()

                # 检查响应状态
                if response.status == 200:
                    # 更新域名延迟（自适应）
                    await self._update_domain_delay(url, response_time)

                return DownloadResponse(
                    url=str(response.url),
                    status=response.status,
                    headers=dict(response.headers),
                    text=text,
                    content=content
                )
                    
        except asyncio.TimeoutError:
            self.logger.error(f"下载超时: {url}")
            raise
        except Exception as e:
            self.logger.error(f"下载请求失败: {url} - {e}")
            raise
    
    def _prepare_headers(self, custom_headers: Dict[str, str]) -> Dict[str, str]:
        """准备请求头"""
        headers = self.default_headers.copy()
        
        # 添加随机User-Agent
        if self.ua_generator:
            headers['User-Agent'] = self.ua_generator.random
        
        # 合并自定义头
        headers.update(custom_headers)
        
        return headers
    
    def _get_proxy(self) -> Optional[str]:
        """获取代理"""
        if not self.proxy_list:
            return None
        
        # 随机选择一个代理
        proxy = random.choice(self.proxy_list)
        return f"http://{proxy}"
    
    def _get_default_headers(self) -> Dict[str, str]:
        """获取默认请求头"""
        headers = self.default_headers.copy()
        
        # 添加随机User-Agent
        if self.ua_generator:
            headers['User-Agent'] = self.ua_generator.random
        
        return headers
    
    async def _add_delay(self):
        """添加随机延迟"""
        if self.delay_range and len(self.delay_range) >= 2:
            min_delay, max_delay = self.delay_range
            delay = random.uniform(min_delay, max_delay)
            await asyncio.sleep(delay)
    
    async def _update_domain_delay(self, url: str, response_time: float):
        """更新域名访问延迟（自适应）"""
        try:
            domain = urlparse(url).netloc
            
            # 初始化域名延迟（如果不存在）
            if domain not in self.domain_delay:
                self.domain_delay[domain] = 1.0
            
            # 基于响应时间调整延迟
            if response_time < 1.0:
                # 响应快，可以减少延迟
                self.domain_delay[domain] = max(0.5, self.domain_delay[domain] * 0.9)
            elif response_time > 5.0:
                # 响应慢，增加延迟
                self.domain_delay[domain] = min(10.0, self.domain_delay[domain] * 1.1)
            
            self.logger.debug(f"更新域名 {domain} 延迟: {self.domain_delay[domain]:.2f}s")
            
        except Exception as e:
            self.logger.error(f"更新域名延迟失败: {e}")
    
    def rotate_user_agent(self) -> str:
        """轮换User-Agent"""
        if self.ua_generator:
            return self.ua_generator.random
        return self.default_headers.get('User-Agent', 'Mozilla/5.0 (compatible; SmartCrawler/1.0)')
    
    async def close(self):
        """关闭会话"""
        if self.session:
            await self.session.close()
            self.session = None
            self.logger.debug("HTTP会话已关闭")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            'download_count': self.download_count,
            'success_count': self.success_count,
            'failure_count': self.failure_count,
            'success_rate': self.success_count / max(1, self.download_count),
            'max_concurrent': self.max_concurrent,
            'timeout': self.timeout,
            'use_proxy': self.use_proxy
        }