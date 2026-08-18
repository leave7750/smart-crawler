"""
爬虫智能体核心类
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin, urlparse

from ..managers.url_manager import URLManager
from ..managers.download_manager import DownloadManager
from ..managers.parser_manager import ParserManager
from ..storage.storage_manager import StorageManager
from ..monitoring.monitor import Monitor


class CrawlerAgent:
    """智能爬虫代理类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化爬虫智能体
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 初始化各个管理器
        self.url_manager = URLManager(config.get('parsing', {}))
        self.download_manager = DownloadManager(config.get('request', {}))
        self.parser_manager = ParserManager(config.get('parsing', {}))
        self.storage_manager = StorageManager(config.get('storage', {}))
        self.monitor = Monitor(config.get('monitoring', {}))
        
        # 爬虫状态
        self.is_running = False
        self.crawled_count = 0
        self.start_time = None
        self.results = []
        
        # 爬取限制
        self.max_depth = config.get('max_depth', 3)
        self.max_pages = config.get('max_pages', 1000)
        self.allowed_domains = config.get('allowed_domains', [])
        
        self.logger.info("爬虫智能体初始化完成")
    
    async def start(self):
        """启动爬虫智能体"""
        self.logger.info("启动爬虫智能体...")
        self.is_running = True
        self.start_time = time.time()
        
        try:
            # 添加起始URL
            start_urls = self.config.get('start_urls', [])
            for url in start_urls:
                await self.url_manager.add_url(url, priority=1, depth=0)
            
            # 启动监控
            await self.monitor.start()
            
            # 启动爬取任务
            await self._crawl_loop()
            
        except Exception as e:
            self.logger.error(f"爬虫执行出错: {e}")
            raise
        finally:
            self.is_running = False
            await self.stop()
    
    async def stop(self):
        """停止爬虫智能体"""
        self.logger.info("停止爬虫智能体...")
        self.is_running = False
        
        # 停止各个组件
        await self.download_manager.close()
        await self.storage_manager.close()
        await self.monitor.stop()
        
        # 统计信息
        if self.start_time:
            duration = time.time() - self.start_time
            self.logger.info(f"爬取统计: 总耗时 {duration:.2f}s, 爬取页面 {self.crawled_count}")
    
    async def _crawl_loop(self):
        """主爬取循环"""
        self.logger.info("开始主爬取循环...")
        
        workers = []
        max_workers = self.config.get('crawler', {}).get('max_concurrent', 5)
        
        # 创建worker任务
        for i in range(max_workers):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            workers.append(worker)
        
        # 等待所有worker完成
        await asyncio.gather(*workers, return_exceptions=True)
        
        self.logger.info("主爬取循环结束")
    
    async def _worker(self, worker_id: str):
        """工作线程"""
        self.logger.debug(f"工作线程 {worker_id} 启动")
        
        while self.is_running and self.crawled_count < self.max_pages:
            try:
                # 获取下一个URL
                url_info = await self.url_manager.get_next_url()
                if not url_info:
                    self.logger.debug(f"工作线程 {worker_id}: 无可用URL，等待...")
                    await asyncio.sleep(1)
                    continue
                
                url, priority, depth = url_info
                
                # 检查爬取深度
                if depth > self.max_depth:
                    self.logger.debug(f"URL {url} 超过最大深度 {self.max_depth}，跳过")
                    continue
                
                # 爬取页面
                start_time = time.time()
                success = await self._crawl_page(url, depth)
                response_time = time.time() - start_time
                
                # 更新统计
                if success:
                    self.crawled_count += 1
                    await self.monitor.record_crawl(url, True, response_time)
                
            except Exception as e:
                self.logger.error(f"工作线程 {worker_id} 出错: {e}")
                await self.monitor.record_error(str(e))
                await asyncio.sleep(1)
        
        self.logger.debug(f"工作线程 {worker_id} 停止")
    
    async def _crawl_page(self, url: str, depth: int) -> bool:
        """爬取单个页面"""
        self.logger.debug(f"爬取页面: {url} (深度: {depth})")
        
        try:
            # 下载页面
            response = await self.download_manager.download(url)
            if not response:
                self.logger.warning(f"下载失败: {url}")
                return False
            
            # 解析内容
            parsed_data = await self.parser_manager.parse(response)
            if parsed_data is None:
                self.logger.warning(f"解析失败: {url}")
                return False
            
            # 数据验证
            if self._validate_data(parsed_data):
                # 存储数据
                await self.storage_manager.store(parsed_data)
                self.results.append(parsed_data)
                
                # 提取新链接
                new_links = self._extract_links(parsed_data, url)
                for link in new_links:
                    if self._should_crawl_link(link):
                        await self.url_manager.add_url(link, priority=1, depth=depth + 1)
                
                return True
            else:
                self.logger.warning(f"数据验证失败: {url}")
                return False
            
        except Exception as e:
            self.logger.error(f"爬取页面 {url} 失败: {e}")
            return False
    
    def _validate_data(self, data: Dict[str, Any]) -> bool:
        """验证数据质量"""
        if not data.get('url'):
            return False
        
        # 检查内容质量
        content = data.get('content', '')
        if len(content) < 20:  # 内容太短（原100字符太长，改为20字符）
            return False
        
        return True
    
    def _extract_links(self, data: Dict[str, Any], base_url: str) -> List[str]:
        """提取页面中的链接"""
        links = []
        
        # 从内容中提取链接
        content_links = data.get('links', [])
        for link in content_links:
            absolute_url = urljoin(base_url, link)
            links.append(absolute_url)
        
        return links
    
    def _should_crawl_link(self, url: str) -> bool:
        """判断是否应该爬取该链接"""
        try:
            parsed = urlparse(url)
            
            # 检查域名限制
            if self.allowed_domains:
                if parsed.netloc not in self.allowed_domains:
                    return False
            
            # 检查URL格式
            if not parsed.scheme in ['http', 'https']:
                return False
            
            return True
            
        except Exception:
            return False
    
    async def get_results(self) -> List[Dict[str, Any]]:
        """获取爬取结果"""
        return self.results.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """获取爬取统计信息"""
        return {
            'crawled_count': self.crawled_count,
            'results_count': len(self.results),
            'is_running': self.is_running,
            'duration': time.time() - self.start_time if self.start_time else 0
        }