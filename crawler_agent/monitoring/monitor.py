"""
监控器 - 负责系统监控和性能统计
"""

import asyncio
import time
import logging
import threading
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Deque
from dataclasses import dataclass, field
import json
import os


@dataclass
class Metric:
    """指标数据"""
    name: str
    value: float
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class PerformanceStats:
    """性能统计"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_bytes_downloaded: int = 0
    average_response_time: float = 0.0
    average_download_speed: float = 0.0
    
    def success_rate(self) -> float:
        """成功率"""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_requests / self.total_requests) * 100
    
    def average_response_time_ms(self) -> float:
        """平均响应时间（毫秒）"""
        return self.average_response_time * 1000
    
    def average_download_speed_kbps(self) -> float:
        """平均下载速度（KB/s）"""
        return (self.average_download_speed / 1024) if self.average_download_speed > 0 else 0.0


class MetricsCollector:
    """指标收集器"""
    
    def __init__(self, max_history: int = 10000):
        """
        初始化指标收集器
        
        Args:
            max_history: 最大历史记录数
        """
        self.max_history = max_history
        self.metrics: Dict[str, Deque[Metric]] = defaultdict(lambda: deque(maxlen=max_history))
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.lock = threading.Lock()
        
        self.logger = logging.getLogger(__name__)
    
    def record_metric(self, name: str, value: float, tags: Optional[Dict[str, str]] = None):
        """记录指标"""
        metric = Metric(name=name, value=value, tags=tags or {})
        
        with self.lock:
            self.metrics[name].append(metric)
    
    def increment_counter(self, name: str, value: int = 1, tags: Optional[Dict[str, str]] = None):
        """增加计数器"""
        with self.lock:
            self.counters[name] += value
            if tags:
                # 记录带标签的指标
                tagged_name = f"{name}:{','.join(f'{k}={v}' for k, v in tags.items())}"
                self.counters[tagged_name] += value
    
    def set_gauge(self, name: str, value: float, tags: Optional[Dict[str, str]] = None):
        """设置计量值"""
        with self.lock:
            self.gauges[name] = value
            if tags:
                # 记录带标签的指标
                tagged_name = f"{name}:{','.join(f'{k}={v}' for k, v in tags.items())}"
                self.gauges[tagged_name] = value
    
    def get_metrics(self, name: str, time_window: timedelta = timedelta(hours=1)) -> List[Metric]:
        """获取指定时间窗口内的指标"""
        cutoff_time = datetime.now() - time_window
        
        with self.lock:
            if name not in self.metrics:
                return []
            
            return [metric for metric in self.metrics[name] if metric.timestamp >= cutoff_time]
    
    def get_counter(self, name: str) -> int:
        """获取计数器值"""
        return self.counters.get(name, 0)
    
    def get_gauge(self, name: str) -> float:
        """获取计量值"""
        return self.gauges.get(name, 0.0)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        with self.lock:
            return {
                'counters': dict(self.counters),
                'gauges': dict(self.gauges),
                'metrics_count': {name: len(metrics) for name, metrics in self.metrics.items()}
            }


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self, window_size: int = 100):
        """
        初始化性能监控器
        
        Args:
            window_size: 滑动窗口大小
        """
        self.window_size = window_size
        self.response_times: Deque[float] = deque(maxlen=window_size)
        self.download_sizes: Deque[int] = deque(maxlen=window_size)
        self.start_time = time.time()
        
        self.stats = PerformanceStats()
        self.lock = threading.Lock()
        
        self.logger = logging.getLogger(__name__)
    
    def record_request(self, success: bool, response_time: float, download_size: int = 0):
        """记录请求"""
        with self.lock:
            self.stats.total_requests += 1
            
            if success:
                self.stats.successful_requests += 1
            else:
                self.stats.failed_requests += 1
            
            # 记录响应时间
            self.response_times.append(response_time)
            
            # 记录下载大小
            if download_size > 0:
                self.stats.total_bytes_downloaded += download_size
                self.download_sizes.append(download_size)
            
            # 更新平均响应时间
            if self.response_times:
                self.stats.average_response_time = sum(self.response_times) / len(self.response_times)
            
            # 更新平均下载速度
            if self.download_sizes and self.response_times:
                total_size = sum(self.download_sizes)
                total_time = sum(self.response_times)
                if total_time > 0:
                    self.stats.average_download_speed = total_size / total_time
    
    def get_stats(self) -> PerformanceStats:
        """获取性能统计"""
        with self.lock:
            return PerformanceStats(
                total_requests=self.stats.total_requests,
                successful_requests=self.stats.successful_requests,
                failed_requests=self.stats.failed_requests,
                total_bytes_downloaded=self.stats.total_bytes_downloaded,
                average_response_time=self.stats.average_response_time,
                average_download_speed=self.stats.average_download_speed
            )


class ResourceMonitor:
    """资源监控器"""
    
    def __init__(self, check_interval: float = 60.0):
        """
        初始化资源监控器
        
        Args:
            check_interval: 检查间隔（秒）
        """
        self.check_interval = check_interval
        self.running = False
        self.monitor_task: Optional[asyncio.Task] = None
        
        self.logger = logging.getLogger(__name__)
    
    async def start(self):
        """开始资源监控"""
        if self.running:
            return
        
        self.running = True
        self.monitor_task = asyncio.create_task(self._monitor_loop())
        self.logger.info("资源监控器已启动")
    
    async def stop(self):
        """停止资源监控"""
        if not self.running:
            return
        
        self.running = False
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
        
        self.logger.info("资源监控器已停止")
    
    async def _monitor_loop(self):
        """监控循环"""
        while self.running:
            try:
                await self._check_resources()
                await asyncio.sleep(self.check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"资源监控错误: {e}")
                await asyncio.sleep(self.check_interval)
    
    async def _check_resources(self):
        """检查资源使用情况"""
        try:
            # CPU使用率
            cpu_percent = await self._get_cpu_usage()
            
            # 内存使用率
            memory_info = await self._get_memory_info()
            
            # 磁盘使用率
            disk_info = await self._get_disk_info()
            
            # 记录指标
            self.logger.info(f"资源使用情况 - CPU: {cpu_percent:.1f}%, "
                           f"内存: {memory_info['percent']:.1f}%, "
                           f"磁盘: {disk_info['percent']:.1f}%")
            
        except Exception as e:
            self.logger.error(f"获取资源信息失败: {e}")
    
    async def _get_cpu_usage(self) -> float:
        """获取CPU使用率"""
        try:
            import psutil
            return psutil.cpu_percent(interval=1)
        except ImportError:
            self.logger.debug("psutil未安装，无法获取CPU使用率")
            return 0.0
        except Exception as e:
            self.logger.error(f"获取CPU使用率失败: {e}")
            return 0.0
    
    async def _get_memory_info(self) -> Dict[str, float]:
        """获取内存信息"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            return {
                'total': memory.total,
                'available': memory.available,
                'percent': memory.percent,
                'used': memory.used
            }
        except ImportError:
            self.logger.debug("psutil未安装，无法获取内存信息")
            return {'percent': 0.0}
        except Exception as e:
            self.logger.error(f"获取内存信息失败: {e}")
            return {'percent': 0.0}
    
    async def _get_disk_info(self) -> Dict[str, float]:
        """获取磁盘信息"""
        try:
            import psutil
            disk = psutil.disk_usage('/')
            return {
                'total': disk.total,
                'free': disk.free,
                'percent': (disk.used / disk.total) * 100 if disk.total > 0 else 0.0,
                'used': disk.used
            }
        except ImportError:
            self.logger.debug("psutil未安装，无法获取磁盘信息")
            return {'percent': 0.0}
        except Exception as e:
            self.logger.error(f"获取磁盘信息失败: {e}")
            return {'percent': 0.0}


class Monitor:
    """系统监控器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化监控器
        
        Args:
            config: 监控配置
        """
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # 初始化组件
        self.metrics_collector = MetricsCollector(
            max_history=self.config.get('max_history', 10000)
        )
        self.performance_monitor = PerformanceMonitor(
            window_size=self.config.get('window_size', 100)
        )
        self.resource_monitor = ResourceMonitor(
            check_interval=self.config.get('resource_check_interval', 60.0)
        )
        
        # 监控状态
        self.start_time = datetime.now()
        self.running = False
        
        self.logger.info("系统监控器初始化完成")
    
    async def start(self):
        """启动监控"""
        if self.running:
            return
        
        self.running = True
        self.start_time = datetime.now()
        
        # 启动资源监控
        await self.resource_monitor.start()
        
        self.logger.info("系统监控器已启动")
    
    async def stop(self):
        """停止监控"""
        if not self.running:
            return
        
        self.running = False
        
        # 停止资源监控
        await self.resource_monitor.stop()
        
        self.logger.info("系统监控器已停止")
    
    def record_request(self, success: bool, response_time: float, download_size: int = 0, 
                      url: str = "", status_code: int = 0):
        """记录请求"""
        self.performance_monitor.record_request(success, response_time, download_size)
        
        # 记录指标
        status = "success" if success else "failed"
        self.metrics_collector.increment_counter("requests_total", 1, {"status": status})
        
        if url:
            self.metrics_collector.record_metric("response_time", response_time, {"url": url})
        
        if status_code > 0:
            self.metrics_collector.increment_counter("requests_by_status", 1, {"status_code": str(status_code)})
    
    def record_url_processed(self, url: str, depth: int = 0):
        """记录URL处理"""
        self.metrics_collector.increment_counter("urls_processed_total")
        self.metrics_collector.increment_counter("urls_by_depth", 1, {"depth": str(depth)})
    
    def record_data_stored(self, url: str, data_size: int):
        """记录数据存储"""
        self.metrics_collector.increment_counter("data_stored_total")
        self.metrics_collector.record_metric("data_size", data_size, {"url": url})
    
    def record_error(self, error_type: str, url: str = ""):
        """记录错误"""
        self.metrics_collector.increment_counter("errors_total", 1, {"type": error_type})
        if url:
            self.metrics_collector.increment_counter("errors_by_url", 1, {"url": url})
    
    def record_crawl(self, url: str, success: bool, response_time: float, 
                     status_code: int = 0, error_msg: str = ""):
        """记录爬取操作"""
        # 记录请求性能
        self.record_request(success, response_time, 0, url, status_code)
        
        # 记录URL处理
        self.record_url_processed(url)
        
        # 如果有错误，记录错误信息
        if not success and error_msg:
            error_type = "network" if "connection" in error_msg.lower() else "parse"
            self.record_error(error_type, url)
    
    def get_performance_stats(self) -> PerformanceStats:
        """获取性能统计"""
        return self.performance_monitor.get_stats()
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """获取指标摘要"""
        stats = self.get_performance_stats()
        
        return {
            'uptime_seconds': (datetime.now() - self.start_time).total_seconds(),
            'performance': {
                'total_requests': stats.total_requests,
                'successful_requests': stats.successful_requests,
                'failed_requests': stats.failed_requests,
                'success_rate': stats.success_rate(),
                'average_response_time_ms': stats.average_response_time_ms(),
                'total_bytes_downloaded': stats.total_bytes_downloaded,
                'average_download_speed_kbps': stats.average_download_speed_kbps()
            },
            'metrics': self.metrics_collector.get_stats()
        }
    
    def export_metrics(self, filepath: str):
        """导出指标到文件"""
        try:
            summary = self.get_metrics_summary()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"指标已导出到: {filepath}")
            
        except Exception as e:
            self.logger.error(f"导出指标失败: {e}")
    
    def print_summary(self):
        """打印监控摘要"""
        summary = self.get_metrics_summary()
        
        print("\n" + "="*50)
        print("系统监控摘要")
        print("="*50)
        print(f"运行时间: {summary['uptime_seconds']:.1f} 秒")
        print(f"总请求数: {summary['performance']['total_requests']}")
        print(f"成功请求: {summary['performance']['successful_requests']}")
        print(f"失败请求: {summary['performance']['failed_requests']}")
        print(f"成功率: {summary['performance']['success_rate']:.1f}%")
        print(f"平均响应时间: {summary['performance']['average_response_time_ms']:.1f} ms")
        print(f"总下载量: {summary['performance']['total_bytes_downloaded'] / 1024 / 1024:.1f} MB")
        print(f"平均下载速度: {summary['performance']['average_download_speed_kbps']:.1f} KB/s")
        print("="*50)