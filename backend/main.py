from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import asyncio
import json
import uuid
from datetime import datetime
import logging
from pathlib import Path
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent.parent))

from crawler_agent.core.agent import CrawlerAgent
from crawler_agent.monitoring.monitor import Monitor as CrawlerMonitor

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="智能爬虫系统", version="2.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量
active_tasks: Dict[str, CrawlerAgent] = {}
task_status: Dict[str, Dict[str, Any]] = {}
websockets: List[WebSocket] = []
monitor_instance = CrawlerMonitor({})

# 数据模型
class TaskCreate(BaseModel):
    name: str = Field(..., description="任务名称")
    urls: List[str] = Field(..., description="起始URL列表")
    max_depth: int = Field(default=2, description="最大爬取深度")
    max_concurrent: int = Field(default=5, description="最大并发数")
    delay_range: tuple = Field(default=(1, 3), description="延迟范围")
    parser_config: Optional[Dict[str, Any]] = Field(default=None, description="解析器配置")

class TaskResponse(BaseModel):
    task_id: str
    name: str
    status: str
    created_at: datetime
    progress: Dict[str, Any]

# WebSocket管理器
class WebSocketManager:
    @staticmethod
    async def broadcast(message: dict):
        """向所有连接的WebSocket客户端广播消息"""
        if websockets:
            disconnected = []
            for websocket in websockets:
                try:
                    await websocket.send_text(json.dumps(message, default=str))
                except:
                    disconnected.append(websocket)
            
            # 移除断开的连接
            for websocket in disconnected:
                websockets.remove(websocket)

# API路由
@app.get("/")
async def root():
    return {"message": "智能爬虫系统 API", "version": "2.0.0"}

@app.post("/api/tasks", response_model=TaskResponse)
async def create_task(task: TaskCreate):
    """创建爬虫任务"""
    task_id = str(uuid.uuid4())
    
    try:
        # 创建爬虫实例
        config = {
            'max_depth': task.max_depth,
            'max_pages': task.max_concurrent * 10,  # 设置一个合理的最大页面数
            'request': {
                'max_concurrent': task.max_concurrent,
                'delay_range': task.delay_range
            },
            'parsing': task.parser_config or {}
        }
        crawler = CrawlerAgent(config=config)
        
        # 保存任务信息
        task_info = {
            "task_id": task_id,
            "name": task.name,
            "urls": task.urls,
            "status": "created",
            "created_at": datetime.now(),
            "started_at": None,
            "completed_at": None,
            "progress": {
                "total_urls": 0,
                "processed_urls": 0,
                "success_count": 0,
                "error_count": 0,
                "current_depth": 0
            }
        }
        
        active_tasks[task_id] = crawler
        task_status[task_id] = task_info
        
        # 广播任务创建消息
        await WebSocketManager.broadcast({
            "type": "task_created",
            "task_id": task_id,
            "task": task_info
        })
        
        logger.info(f"任务创建成功: {task_id}")
        return TaskResponse(**task_info)
        
    except Exception as e:
        logger.error(f"任务创建失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"任务创建失败: {str(e)}")

@app.get("/api/tasks", response_model=List[TaskResponse])
async def get_tasks():
    """获取所有任务"""
    return [TaskResponse(**task_info) for task_info in task_status.values()]

@app.get("/api/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: str):
    """获取指定任务"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return TaskResponse(**task_status[task_id])

@app.post("/api/tasks/{task_id}/start")
async def start_task(task_id: str):
    """启动任务"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task_status[task_id]["status"] != "created":
        raise HTTPException(status_code=400, detail="任务状态错误")
    
    try:
        crawler = active_tasks[task_id]
        task_info = task_status[task_id]
        
        # 启动爬虫任务
        asyncio.create_task(run_crawler_task(task_id, crawler, task_info["urls"]))
        
        task_info["status"] = "running"
        task_info["started_at"] = datetime.now()
        
        # 广播任务启动消息
        await WebSocketManager.broadcast({
            "type": "task_started",
            "task_id": task_id
        })
        
        logger.info(f"任务启动成功: {task_id}")
        return {"message": "任务启动成功", "task_id": task_id}
        
    except Exception as e:
        logger.error(f"任务启动失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"任务启动失败: {str(e)}")

async def run_crawler_task(task_id: str, crawler: CrawlerAgent, urls: List[str]):
    """运行爬虫任务"""
    task_info = task_status[task_id]
    
    try:
        # 设置进度回调
        async def progress_callback(progress_data):
            task_info["progress"].update(progress_data)
            
            # 广播进度更新
            await WebSocketManager.broadcast({
                "type": "progress_update",
                "task_id": task_id,
                "progress": progress_data
            })
        
        # 运行爬虫
        results = []
        
        # 先添加所有URL到URL管理器
        for url in urls:
            # 确保URL格式正确
            if not url.startswith(("http://", "https://")):
                url = f"https://{url}"
                
            # 添加URL到URL管理器
            await crawler.url_manager.add_url(url, priority=1, depth=0)
            logger.info(f"添加URL到爬虫队列: {url}")
        
        # 启动爬虫处理所有URL
        await crawler.start()
        results = crawler.results
        
        # 更新进度
        for i, url in enumerate(urls):
            await progress_callback({
                "processed_urls": i + 1,
                "success_count": task_info["progress"]["success_count"] + 1
            })
            
            # 广播爬取结果
            await WebSocketManager.broadcast({
                "type": "data_fetched",
                "task_id": task_id,
                "url": url,
                "data_count": len(results) // len(urls)  # 简单估算每个URL的数据量
            })
        
        # 任务完成
        task_info["status"] = "completed"
        task_info["completed_at"] = datetime.now()
        
        # 保存结果到文件
        output_file = Path(f"../data/crawler_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{task_id[:8]}.json")
        output_file.parent.mkdir(exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        # 广播任务完成消息
        await WebSocketManager.broadcast({
            "type": "task_completed",
            "task_id": task_id,
            "output_file": str(output_file),
            "total_data": len(results)
        })
        
        logger.info(f"任务完成: {task_id}, 数据量: {len(results)}")
        
    except Exception as e:
        logger.error(f"任务执行失败 {task_id}: {str(e)}")
        
        task_info["status"] = "failed"
        task_info["error"] = str(e)
        
        # 广播任务失败消息
        await WebSocketManager.broadcast({
            "type": "task_failed",
            "task_id": task_id,
            "error": str(e)
        })

@app.post("/api/tasks/{task_id}/stop")
async def stop_task(task_id: str):
    """停止任务"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task_status[task_id]["status"] != "running":
        raise HTTPException(status_code=400, detail="任务未在运行状态")
    
    try:
        # 这里可以添加停止逻辑
        task_status[task_id]["status"] = "stopped"
        
        # 广播任务停止消息
        await WebSocketManager.broadcast({
            "type": "task_stopped",
            "task_id": task_id
        })
        
        logger.info(f"任务停止: {task_id}")
        return {"message": "任务已停止", "task_id": task_id}
        
    except Exception as e:
        logger.error(f"停止任务失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"停止任务失败: {str(e)}")

@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str):
    """删除任务"""
    if task_id not in task_status:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    try:
        # 清理任务数据
        if task_id in active_tasks:
            del active_tasks[task_id]
        
        del task_status[task_id]
        
        # 广播任务删除消息
        await WebSocketManager.broadcast({
            "type": "task_deleted",
            "task_id": task_id
        })
        
        logger.info(f"任务删除: {task_id}")
        return {"message": "任务已删除", "task_id": task_id}
        
    except Exception as e:
        logger.error(f"删除任务失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除任务失败: {str(e)}")

# 数据管理API
@app.get("/api/data")
async def get_data():
    """获取所有爬取的数据文件"""
    data_dir = Path("../data")
    data_files = []
    
    if data_dir.exists():
        for file in data_dir.glob("*.json"):
            stat = file.stat()
            data_files.append({
                "filename": file.name,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime),
                "path": str(file)
            })
    
    return data_files

@app.get("/api/data/{filename}")
async def get_data_file(filename: str):
    """获取数据文件内容"""
    file_path = Path(f"../data/{filename}")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return {
            "filename": filename,
            "data_count": len(data),
            "data": data[:100]  # 限制返回前100条数据
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取文件失败: {str(e)}")

@app.delete("/api/data/{filename}")
async def delete_data_file(filename: str):
    """删除数据文件"""
    file_path = Path(f"../data/{filename}")
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    try:
        file_path.unlink()
        return {"message": "文件已删除", "filename": filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除文件失败: {str(e)}")

# 统计信息API
@app.get("/api/stats")
async def get_stats():
    """获取系统统计信息"""
    total_tasks = len(task_status)
    running_tasks = sum(1 for task in task_status.values() if task["status"] == "running")
    completed_tasks = sum(1 for task in task_status.values() if task["status"] == "completed")
    
    # 统计数据文件
    data_dir = Path("../data")
    total_data_files = 0
    total_data_size = 0
    
    if data_dir.exists():
        for file in data_dir.glob("*.json"):
            total_data_files += 1
            total_data_size += file.stat().st_size
    
    return {
        "total_tasks": total_tasks,
        "running_tasks": running_tasks,
        "completed_tasks": completed_tasks,
        "total_data_files": total_data_files,
        "total_data_size": total_data_size,
        "system_status": "running"
    }

# WebSocket连接
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接端点"""
    await websocket.accept()
    websockets.append(websocket)
    
    try:
        # 发送当前状态
        await websocket.send_text(json.dumps({
            "type": "connection_established",
            "stats": await get_stats(),
            "tasks": [task_info for task_info in task_status.values()]
        }, default=str))
        
        # 保持连接
        while True:
            data = await websocket.receive_text()
            # 可以处理客户端消息
            
    except WebSocketDisconnect:
        websockets.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket错误: {str(e)}")
        if websocket in websockets:
            websockets.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)