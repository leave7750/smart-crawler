"""
存储管理器 - 负责数据存储和管理
"""

import asyncio
import json
import csv
import logging
import os
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


class BaseStorage(ABC):
    """存储基类"""
    
    @abstractmethod
    async def store(self, data: Dict[str, Any]) -> bool:
        """存储数据"""
        pass
    
    @abstractmethod
    async def close(self):
        """关闭存储连接"""
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        pass


class FileStorage(BaseStorage):
    """文件存储"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 文件配置
        self.format = config.get('format', 'json')
        self.base_path = Path(config.get('path', './data'))
        self.file_prefix = config.get('prefix', 'crawler_data')
        
        # 创建目录
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        # 统计信息
        self.store_count = 0
        self.file_count = 0
        
        # 缓冲区配置
        self.buffer_size = config.get('buffer_size', 100)
        self.buffer: List[Dict[str, Any]] = []
        
        self.logger.info(f"文件存储初始化完成 (路径: {self.base_path}, 格式: {self.format})")
    
    async def store(self, data: Dict[str, Any]) -> bool:
        """存储数据到文件"""
        try:
            # 添加时间戳
            data['store_time'] = datetime.now().isoformat()
            
            # 添加到缓冲区
            self.buffer.append(data)
            
            # 如果缓冲区满了，写入文件
            if len(self.buffer) >= self.buffer_size:
                await self._flush_buffer()
            
            self.store_count += 1
            return True
            
        except Exception as e:
            self.logger.error(f"文件存储失败: {e}")
            return False
    
    async def _flush_buffer(self):
        """刷新缓冲区到文件"""
        if not self.buffer:
            return
        
        try:
            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.file_prefix}_{timestamp}_{self.file_count}.{self.format}"
            filepath = self.base_path / filename
            
            if self.format == 'json':
                await self._write_json(filepath)
            elif self.format == 'csv':
                await self._write_csv(filepath)
            elif self.format == 'jsonl':
                await self._write_jsonl(filepath)
            
            # 清空缓冲区
            self.buffer.clear()
            self.file_count += 1
            
            self.logger.debug(f"数据写入文件: {filepath}")
            
        except Exception as e:
            self.logger.error(f"刷新缓冲区失败: {e}")
    
    async def _write_json(self, filepath: Path):
        """写入JSON文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.buffer, f, ensure_ascii=False, indent=2)
    
    async def _write_csv(self, filepath: Path):
        """写入CSV文件"""
        if not self.buffer:
            return
        
        # 获取所有可能的字段
        all_fields = set()
        for item in self.buffer:
            all_fields.update(item.keys())
        
        fieldnames = sorted(all_fields)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.buffer)
    
    async def _write_jsonl(self, filepath: Path):
        """写入JSON Lines文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            for item in self.buffer:
                json.dump(item, f, ensure_ascii=False)
                f.write('\n')
    
    async def close(self):
        """关闭存储"""
        # 刷新剩余缓冲区
        if self.buffer:
            await self._flush_buffer()
        
        self.logger.info(f"文件存储关闭 (存储数量: {self.store_count}, 文件数量: {self.file_count})")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            'store_count': self.store_count,
            'file_count': self.file_count,
            'buffer_size': len(self.buffer),
            'format': self.format,
            'base_path': str(self.base_path)
        }


class MongoStorage(BaseStorage):
    """MongoDB存储"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # MongoDB配置
        self.host = config.get('host', 'localhost')
        self.port = config.get('port', 27017)
        self.database = config.get('database', 'crawler_data')
        self.collection = config.get('collection', 'pages')
        self.username = config.get('username')
        self.password = config.get('password')
        
        # 统计信息
        self.store_count = 0
        
        # MongoDB客户端
        self.client = None
        self.db = None
        self.coll = None
        
        self.logger.info(f"MongoDB存储初始化完成 (主机: {self.host}:{self.port}, 数据库: {self.database})")
    
    async def setup(self):
        """设置MongoDB连接"""
        try:
            import motor.motor_asyncio
            
            # 构建连接字符串
            if self.username and self.password:
                connection_string = f"mongodb://{self.username}:{self.password}@{self.host}:{self.port}"
            else:
                connection_string = f"mongodb://{self.host}:{self.port}"
            
            # 创建客户端
            self.client = motor.motor_asyncio.AsyncIOMotorClient(connection_string)
            self.db = self.client[self.database]
            self.coll = self.db[self.collection]
            
            # 测试连接
            await self.client.admin.command('ping')
            
            self.logger.info("MongoDB连接成功")
            
        except Exception as e:
            self.logger.error(f"MongoDB连接失败: {e}")
            raise
    
    async def store(self, data: Dict[str, Any]) -> bool:
        """存储数据到MongoDB"""
        try:
            if not self.coll:
                await self.setup()
            
            # 添加时间戳
            data['store_time'] = datetime.now()
            
            # 插入数据
            result = await self.coll.insert_one(data)
            
            if result.inserted_id:
                self.store_count += 1
                return True
            else:
                return False
                
        except Exception as e:
            self.logger.error(f"MongoDB存储失败: {e}")
            return False
    
    async def close(self):
        """关闭MongoDB连接"""
        if self.client:
            self.client.close()
            self.logger.info(f"MongoDB连接关闭 (存储数量: {self.store_count})")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            'store_count': self.store_count,
            'host': f"{self.host}:{self.port}",
            'database': self.database,
            'collection': self.collection
        }


class StorageManager:
    """存储管理器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化存储管理器
        
        Args:
            config: 存储配置
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 存储类型
        self.storage_type = config.get('type', 'file')
        
        # 创建存储实例
        self.storage = self._create_storage()
        
        # 统计信息
        self.total_stored = 0
        
        self.logger.info(f"存储管理器初始化完成 (类型: {self.storage_type})")
    
    def _create_storage(self) -> BaseStorage:
        """创建存储实例"""
        if self.storage_type == 'file':
            return FileStorage(self.config.get('file', {}))
        elif self.storage_type == 'mongodb':
            return MongoStorage(self.config.get('mongodb', {}))
        else:
            self.logger.warning(f"未知存储类型 {self.storage_type}，使用文件存储")
            return FileStorage(self.config.get('file', {}))
    
    async def store(self, data: Dict[str, Any]) -> bool:
        """
        存储数据
        
        Args:
            data: 要存储的数据
            
        Returns:
            是否成功
        """
        try:
            # 数据预处理
            processed_data = self._preprocess_data(data)
            
            # 存储数据
            success = await self.storage.store(processed_data)
            
            if success:
                self.total_stored += 1
                self.logger.debug(f"数据存储成功: {data.get('url', 'unknown')}")
            else:
                self.logger.warning(f"数据存储失败: {data.get('url', 'unknown')}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"存储数据失败: {e}")
            return False
    
    def _preprocess_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """预处理数据"""
        # 移除空值
        cleaned_data = {k: v for k, v in data.items() if v is not None and v != ""}
        
        # 限制文本长度（可选）
        max_text_length = self.config.get('max_text_length', 100000)
        if 'content' in cleaned_data and len(cleaned_data['content']) > max_text_length:
            cleaned_data['content'] = cleaned_data['content'][:max_text_length] + "..."
        
        # 添加处理时间戳
        cleaned_data['processed_at'] = datetime.now().isoformat()
        
        return cleaned_data
    
    async def close(self):
        """关闭存储管理器"""
        if self.storage:
            await self.storage.close()
        
        self.logger.info(f"存储管理器关闭 (总存储数量: {self.total_stored})")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        storage_stats = self.storage.get_stats() if self.storage else {}
        
        return {
            'storage_type': self.storage_type,
            'total_stored': self.total_stored,
            'storage_stats': storage_stats
        }