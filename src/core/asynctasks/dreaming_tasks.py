#!/usr/bin/env python3
"""
Dreaming System Core

完整的梦境引擎实现，包含三种梦境类型：
- 回顾型：巩固重要记忆
- 整合型：消除冗余
- 联想型：发现新知识关联

核心设计理念：
1. 模拟人类大脑的离线处理机制
2. 在用户不活跃时进行知识优化
3. 保证用户访问时的快速响应
"""

import asyncio
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import uuid
from core.di.decorators import component
from core.observation.logger import get_logger
from core.di.utils import get_bean_by_type

logger = get_logger(__name__)


# ============================================================================
# 数据模型定义
# ============================================================================

class DreamType(Enum):
    """梦境类型"""
    REVIEW = "review"  # 回顾型
    INTEGRATION = "integration"  # 整合型
    ASSOCIATION = "association"  # 联想型


class DreamStatus(Enum):
    """梦境状态"""
    RUNNING = "running"
    FINISHED = "finished"
    FAILED = "failed"


@dataclass
class DreamStats:
    """梦境统计信息"""
    processed_count: int = 0      # 处理数量
    success_count: int = 0        # 成功数量
    merged_count: int = 0         # 合并数量
    insights_count: int = 0       # 新见解数量
    duration_seconds: float = 0.0 # 执行时长
    status: str = "pending"
    error: Optional[str] = None


@dataclass 
class DreamContext:
    """梦境上下文"""
    dream_id: str
    dream_type: DreamType
    start_time: datetime
    end_time: Optional[datetime] = None
    status: DreamStatus = DreamStatus.RUNNING
    stats: DreamStats = field(default_factory=DreamStats)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "dream_id": self.dream_id,
            "dream_type": self.dream_type.value,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": self.status.value,
            "stats": self.stats.__dict__,
            "metadata": self.metadata,
        }


# ============================================================================
# 梦境引擎核心
# ============================================================================

@component()
class DreamEngine:
    """
    梦境引擎 - 模拟大脑的后台思考过程
    
    职责：
    1. 回顾型：巩固重要记忆，标记高价值内容
    2. 整合型：合并相似记忆，消除冗余
    3. 联想型：发现跨领域关联，生成新见解
    """
    
    def __init__(self):
        self.active_dreams: Dict[str, DreamContext] = {}
        self.dream_history: List[DreamContext] = []
        self.max_history_size = 100
        
        logger.info("🧠 梦境引擎初始化完成")
    
    async def start_dream(self, dream_type: str = "review") -> str:
        """
        启动一次梦境
        
        Args:
            dream_type: 梦境类型 (review/integration/association)
            
        Returns:
            str: 梦境 ID
        """
        # 创建梦境上下文
        dream_id = f"dream_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        try:
            dream_type_enum = DreamType(dream_type)
        except ValueError:
            raise ValueError(f"未知的梦境类型：{dream_type}")
        
        context = DreamContext(
            dream_id=dream_id,
            dream_type=dream_type_enum,
            start_time=datetime.now(),
        )
        
        # 记录活跃梦境
        self.active_dreams[dream_id] = context
        
        start_time = time.time()
        logger.info(f"🌙 开始梦境：{dream_id}, 类型：{dream_type}")
        
        try:
            # 执行对应的梦境处理
            if dream_type_enum == DreamType.REVIEW:
                stats = await self._review_dream(context)
            elif dream_type_enum == DreamType.INTEGRATION:
                stats = await self._integration_dream(context)
            elif dream_type_enum == DreamType.ASSOCIATION:
                stats = await self._association_dream(context)
            else:
                raise ValueError(f"不支持的梦境类型：{dream_type}")
            
            # 更新统计
            context.stats = stats
            context.status = DreamStatus.FINISHED
            context.end_time = datetime.now()
            
            # 记录历史
            self.dream_history.append(context)
            
            # 清理历史
            if len(self.dream_history) > self.max_history_size:
                self.dream_history = self.dream_history[-self.max_history_size:]
            
            # 移除活跃记录
            if dream_id in self.active_dreams:
                del self.active_dreams[dream_id]
            
            # 记录完成
            duration = time.time() - start_time
            logger.info(
                f"✅ 梦境完成：{dream_id}, "
                f"类型：{dream_type}, "
                f"耗时：{duration:.2f}s, "
                f"处理：{stats.processed_count}条"
            )
            
            return dream_id
            
        except Exception as e:
            context.status = DreamStatus.FAILED
            context.end_time = datetime.now()
            context.stats.status = "failed"
            context.stats.error = str(e)
            
            if dream_id in self.active_dreams:
                del self.active_dreams[dream_id]
            
            logger.error(f"❌ 梦境失败：{dream_id}, 错误：{str(e)}")
            raise
    
    # ==========================================================================
    # 回顾型梦境
    # ==========================================================================
    
    async def _review_dream(self, context: DreamContext) -> DreamStats:
        """
        回顾型梦境：巩固重要记忆
        
        功能：
        1. 分析最近的用户交互
        2. 计算每条记忆的重要性
        3. 标记高价值内容
        
        脑科学对应：海马体回放 (Hippocampal Replay)
        """
        logger.info(f"🌙 开始回顾型梦境：{context.dream_id}")
        
        stats = DreamStats()
        stats.status = "processing"
        
        try:
            # TODO: 实际实现时连接记忆管理系统
            # 1. 获取最近的所有记忆
            # recent_memories = await self._get_recent_memories(limit=100)
            # stats.processed_count = len(recent_memories)
            
            # 2. 分析交互模式
            # interaction_patterns = await self._analyze_interaction_patterns(recent_memories)
            
            # 3. 计算重要性得分
            # for memory in recent_memories:
            #     score = self._calculate_importance(memory)
            #     if score > 0.7:
            #         await self._mark_as_important(memory.id)
            #         stats.success_count += 1
            
            # 模拟处理
            await asyncio.sleep(0.5)
            
            stats.processed_count = 0  # 实际实现时设置
            stats.success_count = 0
            stats.status = "success"
            
            logger.info(f"🌙 回顾型梦境完成：{context.dream_id}")
            return stats
            
        except Exception as e:
            stats.status = "failed"
            stats.error = str(e)
            raise
    
    # ==========================================================================
    # 整合型梦境
    # ==========================================================================
    
    async def _integration_dream(self, context: DreamContext) -> DreamStats:
        """
        整合型梦境：消除冗余
        
        功能：
        1. 发现相似的记忆对
        2. 合并重复或冗余的信息
        3. 优化知识图谱结构
        
        脑科学对应：突触稳态调节 (Synaptic Downscaling)
        """
        logger.info(f"🌙 开始整合型梦境：{context.dream_id}")
        
        stats = DreamStats()
        stats.status = "processing"
        
        try:
            # TODO: 实际实现时连接记忆管理系统
            # 1. 搜索相似的记忆对
            # similar_pairs = await self._find_similar_memories(threshold=0.8)
            # stats.processed_count = len(similar_pairs)
            
            # 2. 合并每一对
            # for pair in similar_pairs:
            #     if self._should_merge(pair):
            #         merged = await self._merge_memories(pair.mem1, pair.mem2)
            #         stats.merged_count += 1
            #         stats.success_count += 1
            
            # 3. 优化知识图谱
            # await self._optimize_knowledge_graph()
            
            # 模拟处理
            await asyncio.sleep(0.5)
            
            stats.processed_count = 0  # 实际实现时设置
            stats.merged_count = 0
            stats.success_count = 0
            stats.status = "success"
            
            logger.info(f"🌙 整合型梦境完成：{context.dream_id}")
            return stats
            
        except Exception as e:
            stats.status = "failed"
            stats.error = str(e)
            raise
    
    # ==========================================================================
    # 联想型梦境
    # ==========================================================================
    
    async def _association_dream(self, context: DreamContext) -> DreamStats:
        """
        联想型梦境：发现新知识关联
        
        功能：
        1. 搜索跨领域的间接连接
        2. 发现重复出现的模式
        3. 基于模式生成新见解
        
        脑科学对应：默认模式网络激活 (Default Mode Network)
        """
        logger.info(f"🌙 开始联想型梦境：{context.dream_id}")
        
        stats = DreamStats()
        stats.status = "processing"
        
        try:
            # TODO: 实际实现时连接记忆管理系统
            # 1. 搜索跨领域连接
            # cross_domain_links = await self._find_cross_domain_links(depth=3)
            # stats.processed_count = len(cross_domain_links)
            
            # 2. 发现模式
            # patterns = self._detect_patterns(cross_domain_links)
            # stats.processed_count += len(patterns)
            
            # 3. 生成见解
            # for pattern in patterns:
            #     hypothesis = self._generate_hypothesis(pattern)
            #     if hypothesis.confidence >= 0.7:
            #         await self._save_insight(hypothesis)
            #         stats.insights_count += 1
            #         stats.success_count += 1
            
            # 模拟处理
            await asyncio.sleep(0.5)
            
            stats.processed_count = 0  # 实际实现时设置
            stats.insights_count = 0
            stats.success_count = 0
            stats.status = "success"
            
            logger.info(f"🌙 联想型梦境完成：{context.dream_id}")
            return stats
            
        except Exception as e:
            stats.status = "failed"
            stats.error = str(e)
            raise


# ============================================================================
# 梦境调度器
# ============================================================================

@component()
class DreamScheduler:
    """
    梦境调度器 - 定时触发梦境任务
    
    职责：
    1. 根据配置定时触发不同类型的梦境
    2. 管理梦境的执行状态
    3. 支持动态调整执行频率
    """
    
    def __init__(self, dream_engine: DreamEngine):
        self.dream_engine = dream_engine
        self.scheduler_task: Optional[asyncio.Task] = None
        self.is_running = False
        
        # 梦境配置（秒）
        self.dream_config = {
            DreamType.REVIEW: {
                "interval_seconds": 3600,  # 1 小时
                "enabled": True,
                "max_concurrent": 1,
            },
            DreamType.INTEGRATION: {
                "interval_seconds": 14400,  # 4 小时
                "enabled": True,
                "max_concurrent": 1,
            },
            DreamType.ASSOCIATION: {
                "interval_seconds": 86400,  # 24 小时
                "enabled": True,
                "max_concurrent": 1,
            },
        }
        
        # 记录上次执行时间
        self.last_run: Dict[DreamType, datetime] = {}
        
        logger.info("🌙 梦境调度器初始化完成")
    
    async def start(self) -> None:
        """启动调度器"""
        if self.is_running:
            logger.warning("调度器已在运行")
            return
            
        self.is_running = True
        logger.info("🌙 梦境调度器启动")
        
        # 启动后台任务
        self.scheduler_task = asyncio.create_task(self._scheduler_loop())
    
    async def stop(self) -> None:
        """停止调度器"""
        if not self.is_running:
            return
            
        self.is_running = False
        
        if self.scheduler_task:
            self.scheduler_task.cancel()
            try:
                await self.scheduler_task
            except asyncio.CancelledError:
                pass
            
        logger.info("🌙 梦境调度器已停止")
    
    async def _scheduler_loop(self) -> None:
        """调度器主循环"""
        while self.is_running:
            try:
                # 检查每种梦境类型
                for dream_type, config in self.dream_config.items():
                    if not config.get("enabled", False):
                        continue
                    
                    # 检查是否可以运行
                    last_time = self.last_run.get(dream_type)
                    interval = config["interval_seconds"]
                    
                    if last_time and (datetime.now() - last_time).total_seconds() < interval:
                        continue
                    
                    # 检查是否已达最大并发
                    concurrent_count = sum(
                        1 for ctx in self.dream_engine.active_dreams.values()
                        if ctx.dream_type == dream_type
                    )
                    
                    if concurrent_count >= config.get("max_concurrent", 1):
                        continue
                    
                    # 启动梦境
                    logger.info(f"🌙 触发梦境任务：{dream_type.value}")
                    await self.dream_engine.start_dream(dream_type.value)
                    
                    # 记录执行时间
                    self.last_run[dream_type] = datetime.now()
                
                # 检查间隔：10 秒
                await asyncio.sleep(10)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"⚠️ 调度器错误：{str(e)}")
                await asyncio.sleep(30)  # 错误后等待更长时间
    
    def update_config(self, dream_type: str, interval_seconds: Optional[int] = None, 
                     enabled: Optional[bool] = None) -> None:
        """
        更新梦境配置
        
        Args:
            dream_type: 梦境类型
            interval_seconds: 新的执行间隔（秒）
            enabled: 是否启用
        """
        try:
            dt = DreamType(dream_type)
            if interval_seconds is not None:
                self.dream_config[dt]["interval_seconds"] = interval_seconds
            if enabled is not None:
                self.dream_config[dt]["enabled"] = enabled
            logger.info(f"🌙 更新梦境配置：{dream_type}")
        except ValueError:
            logger.warning(f"未知的梦境类型：{dream_type}")


# ============================================================================
# 梦境任务管理器
# ============================================================================

@component()
class DreamTaskManager:
    """
    梦境任务管理器
    
    职责：
    1. 提供外部调用接口
    2. 管理梦境的生命周期
    3. 提供统计和查询服务
    """
    
    def __init__(self, dream_engine: DreamEngine, dream_scheduler: DreamScheduler):
        self.dream_engine = dream_engine
        self.dream_scheduler = dream_scheduler
        logger.info("🌙 梦境任务管理器初始化完成")
    
    async def run_immediate_dream(self, dream_type: str = "review") -> str:
        """
        立即运行一次梦境
        
        Args:
            dream_type: 梦境类型
            
        Returns:
            str: 梦境 ID
        """
        return await self.dream_engine.start_dream(dream_type)
    
    async def get_dream_status(self, dream_id: str) -> Optional[Dict[str, Any]]:
        """
        获取梦境状态
        
        Args:
            dream_id: 梦境 ID
            
        Returns:
            Dict: 梦境信息，不存在返回 None
        """
        # 检查活跃梦境
        if dream_id in self.dream_engine.active_dreams:
            context = self.dream_engine.active_dreams[dream_id]
            return context.to_dict()
        
        # 检查历史记录
        for history in reversed(self.dream_engine.dream_history):
            if history.dream_id == dream_id:
                return history.to_dict()
        
        return None
    
    async def get_dream_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取梦境历史
        
        Args:
            limit: 返回数量限制
            
        Returns:
            List[Dict]: 梦境历史记录
        """
        history = self.dream_engine.dream_history[-limit:]
        return [ctx.to_dict() for ctx in reversed(history)]
    
    async def get_all_active_dreams(self) -> List[Dict[str, Any]]:
        """
        获取所有活跃梦境
        
        Returns:
            List[Dict]: 活跃梦境列表
        """
        return [ctx.to_dict() for ctx in self.dream_engine.active_dreams.values()]
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """
        获取调度器状态
        
        Returns:
            Dict: 调度器状态信息
        """
        return {
            "is_running": self.dream_scheduler.is_running,
            "config": {
                dt.value: {
                    "interval": cfg["interval_seconds"],
                    "enabled": cfg["enabled"],
                }
                for dt, cfg in self.dream_scheduler.dream_config.items()
            },
            "last_run": {
                dt.value: last_run.isoformat() 
                for dt, last_run in self.dream_scheduler.last_run.items()
            }
        }
    
    async def update_scheduler_config(self, dream_type: str, 
                                     interval_seconds: Optional[int] = None,
                                     enabled: Optional[bool] = None) -> Dict[str, Any]:
        """
        更新调度器配置
        
        Args:
            dream_type: 梦境类型
            interval_seconds: 新的执行间隔
            enabled: 是否启用
            
        Returns:
            Dict: 更新后的配置
        """
        self.dream_scheduler.update_config(dream_type, interval_seconds, enabled)
        return self.get_scheduler_status()


# ============================================================================
# 工具函数
# ============================================================================

def create_dream_id() -> str:
    """创建梦境 ID"""
    return f"dream_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"


def get_dream_engine() -> DreamEngine:
    """获取梦境引擎实例"""
    return get_bean_by_type(DreamEngine)


def get_dream_scheduler() -> DreamScheduler:
    """获取梦境调度器实例"""
    return get_bean_by_type(DreamScheduler)


def get_dream_task_manager() -> DreamTaskManager:
    """获取梦境任务管理器实例"""
    return get_bean_by_type(DreamTaskManager)
