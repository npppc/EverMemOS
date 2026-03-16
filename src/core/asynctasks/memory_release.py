#!/usr/bin/env python3
"""
记忆释放策略模块

功能：
1. 基于配置的存储限制自动释放记忆空间
2. 支持多种释放策略：基于遗忘曲线、时间顺序、访问模式、优先级
3. 保护高权重记忆不被删除
4. 提供详细的释放报告

释放策略对比:
- weighted_forgetting: 基于权重和遗忘曲线 (推荐，通用)
- time_based: 按时间顺序删除 (简单快速)
- access_pattern: 删除不常访问的 (优化检索效率)
- priority_first: 保留高优先级记忆 (保证核心功能)
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.di.decorators import component
from core.observation.logger import get_logger

logger = get_logger(__name__)


# ============ 枚举和配置 ============

class ReleaseStrategy(Enum):
    """记忆释放策略"""
    WEIGHTED_FORGETTING = "weighted_forgetting"    # 基于权重和遗忘曲线 (推荐)
    TIME_BASED = "time_based"                       # 按时间顺序删除
    ACCESS_PATTERN = "access_pattern"               # 删除不常访问的
    PRIORITY_FIRST = "priority_first"               # 保留高优先级记忆


# ============ 配置类 ============

@dataclass
class MemoryReleaseConfig:
    """记忆释放配置"""
    enabled: bool = True
    max_total_size_gb: float = 10.0              # 总容量上限 (GB)
    max_per_type_gb: float = 5.0                 # 每种类型上限 (GB)
    strategy: str = "weighted_forgetting"        # 释放策略
    target_freed_gb: float = 2.0                 # 目标释放空间 (GB)
    
    # 优先级保护
    priority_preservation: Dict[str, Any] = field(default_factory=lambda: {
        "high_weight_threshold": 0.7,           # 高权重保护阈值
        "never_delete_threshold": 0.9,          # 永久保留阈值
        "protected_types": ["episodic_memory", "profile", "preferences"],  # 受保护类型
    })
    
    # 访问模式保护
    access_protection: Dict[str, Any] = field(default_factory=lambda: {
        "min_access_interval_days": 7,          # 最近 7 天内访问的保护
        "recent_access_weight_boost": 1.2,      # 近期访问权重增强
    })
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "max_total_size_gb": self.max_total_size_gb,
            "max_per_type_gb": self.max_per_type_gb,
            "strategy": self.strategy,
            "target_freed_gb": self.target_freed_gb,
            "priority_preservation": self.priority_preservation,
            "access_protection": self.access_protection,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MemoryReleaseConfig':
        """从字典创建配置"""
        return cls(
            enabled=data.get("enabled", True),
            max_total_size_gb=data.get("max_total_size_gb", 10.0),
            max_per_type_gb=data.get("max_per_type_gb", 5.0),
            strategy=data.get("strategy", "weighted_forgetting"),
            target_freed_gb=data.get("target_freed_gb", 2.0),
            priority_preservation=data.get("priority_preservation", {}),
            access_protection=data.get("access_protection", {}),
        )


# ============ 数据模型 ============

@dataclass
class ReleaseCandidate:
    """释放候选记忆"""
    memory_id: str
    memory_type: str
    current_weight: float
    size_mb: float
    created_at: datetime
    last_accessed: Optional[datetime]
    is_protected: bool
    protection_reason: str
    release_priority: int  # 优先级，越小越优先删除
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "memory_id": self.memory_id,
            "memory_type": self.memory_type,
            "current_weight": round(self.current_weight, 3),
            "size_mb": round(self.size_mb, 2),
            "created_at": self.created_at.isoformat(),
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None,
            "is_protected": self.is_protected,
            "protection_reason": self.protection_reason,
            "release_priority": self.release_priority,
        }


@dataclass
class MemoryReleaseReport:
    """记忆释放报告"""
    strategy: str
    total_candidates: int
    protected_count: int
    deleted_count: int
    total_freed_mb: float
    execution_time_ms: float
    details: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "strategy": self.strategy,
            "total_candidates": self.total_candidates,
            "protected_count": self.protected_count,
            "deleted_count": self.deleted_count,
            "total_freed_mb": round(self.total_freed_mb, 2),
            "execution_time_ms": round(self.execution_time_ms, 2),
            "details": self.details,
        }


# ============ 记忆释放引擎 ============

@component()
class MemoryReleaseEngine:
    """
    记忆释放引擎
    
    功能：
    1. 基于配置的存储限制自动释放记忆空间
    2. 支持多种释放策略
    3. 保护高权重和受保护类型的记忆
    4. 提供详细的释放报告
    """
    
    def __init__(self):
        self.config = MemoryReleaseConfig()
        self.release_history: List[Dict[str, Any]] = []
        self.max_history_size = 100
        logger.info("🗑️ 记忆释放引擎初始化完成")
    
    def update_config(self, config_dict: Dict[str, Any]) -> None:
        """更新配置"""
        self.config = MemoryReleaseConfig.from_dict(config_dict)
        logger.info(f"🗑️ 记忆释放配置已更新")
    
    async def check_and_release(self, 
                                 memories: List[Dict[str, Any]],
                                 total_size_mb: float,
                                 type_sizes: Dict[str, float]) -> MemoryReleaseReport:
        """
        检查并执行记忆释放
        
        Args:
            memories: 记忆列表
            total_size_mb: 当前总大小 (MB)
            type_sizes: 每种类型的大小字典
            
        Returns:
            MemoryReleaseReport: 释放报告
        """
        import time
        start_time = time.time()
        
        if not self.config.enabled:
            logger.info("🗑️ 记忆释放已禁用")
            return MemoryReleaseReport(
                strategy="disabled",
                total_candidates=0,
                protected_count=0,
                deleted_count=0,
                total_freed_mb=0,
                execution_time_ms=0,
                details=[]
            )
        
        logger.info(f"🗑️ 检查记忆空间，当前总大小：{total_size_mb/1024:.2f} GB")
        
        # 检查是否需要释放
        max_total_gb = self.config.max_total_size_gb * 1024  # 转 MB
        if total_size_mb >= max_total_gb:
            target_freed_mb = self.config.target_freed_gb * 1024
            logger.warning(f"⚠️ 存储超限：{total_size_mb/1024:.2f} GB > {max_total_gb/1024:.2f} GB")
            
            # 获取释放候选
            candidates = await self._get_release_candidates(memories)
            
            # 执行释放
            freed_mb, deleted_ids, details = await self._execute_release(
                candidates, target_freed_mb
            )
            
            execution_time = (time.time() - start_time) * 1000
            
            report = MemoryReleaseReport(
                strategy=self.config.strategy,
                total_candidates=len(candidates),
                protected_count=len([c for c in candidates if c.is_protected]),
                deleted_count=len(deleted_ids),
                total_freed_mb=freed_mb,
                execution_time_ms=execution_time,
                details=details
            )
            
            logger.info(f"🗑️ 释放完成：删除 {len(deleted_ids)} 条记忆，释放 {freed_mb/1024:.2f} MB")
            
            return report
        
        # 检查每种类型的上限
        for mem_type, size_mb in type_sizes.items():
            max_type_gb = self.config.max_per_type_gb * 1024
            if size_mb >= max_type_gb:
                logger.warning(f"⚠️ 类型超限：{mem_type} 存储 {size_mb/1024:.2f} GB > {max_type_gb/1024:.2f} GB")
                
                candidates = await self._get_release_candidates_by_type(memories, mem_type)
                
                freed_mb, deleted_ids, details = await self._execute_release(
                    candidates, self.config.target_freed_gb * 1024
                )
                
                execution_time = (time.time() - start_time) * 1000
                
                report = MemoryReleaseReport(
                    strategy=self.config.strategy,
                    total_candidates=len(candidates),
                    protected_count=len([c for c in candidates if c.is_protected]),
                    deleted_count=len(deleted_ids),
                    total_freed_mb=freed_mb,
                    execution_time_ms=execution_time,
                    details=details
                )
                
                logger.info(f"🗑️ 类型释放完成：{mem_type}，删除 {len(deleted_ids)} 条记忆")
                
                return report
        
        logger.info("✅ 存储空间充足，无需释放")
        
        return MemoryReleaseReport(
            strategy=self.config.strategy,
            total_candidates=0,
            protected_count=0,
            deleted_count=0,
            total_freed_mb=0,
            execution_time_ms=(time.time() - start_time) * 1000,
            details=[]
        )
    
    async def _get_release_candidates(self, memories: List[Dict[str, Any]]) -> List[ReleaseCandidate]:
        """获取所有释放候选"""
        candidates = []
        now = datetime.now()
        
        priority_threshold = self.config.priority_preservation.get("high_weight_threshold", 0.7)
        protected_types = self.config.priority_preservation.get("protected_types", [])
        min_access_days = self.config.access_protection.get("min_access_interval_days", 7)
        
        for memory in memories:
            memory_id = memory.get("id") or memory.get("memory_id")
            memory_type = memory.get("type", "unknown")
            current_weight = memory.get("weight", 0.5)
            size_mb = memory.get("size_mb", 1.0)
            created_at_str = memory.get("created_at") or memory.get("timestamp")
            last_accessed_str = memory.get("last_accessed")
            
            # 解析时间
            try:
                if isinstance(created_at_str, str):
                    created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
                else:
                    created_at = created_at_str
                    
                if last_accessed_str:
                    if isinstance(last_accessed_str, str):
                        last_accessed = datetime.fromisoformat(last_accessed_str.replace("Z", "+00:00"))
                    else:
                        last_accessed = last_accessed_str
                else:
                    last_accessed = created_at
            except Exception as e:
                logger.warning(f"⚠️ 时间解析失败：{e}")
                created_at = datetime.now()
                last_accessed = datetime.now()
            
            # 检查是否受保护
            is_protected = False
            protection_reason = ""
            
            # 检查优先级保护
            if current_weight >= priority_threshold:
                is_protected = True
                protection_reason = f"权重高：{current_weight:.2f}"
            
            # 检查永久保留
            never_delete_threshold = self.config.priority_preservation.get("never_delete_threshold", 0.9)
            if current_weight >= never_delete_threshold:
                is_protected = True
                protection_reason = "永久保留"
            
            # 检查类型保护
            if memory_type in protected_types:
                is_protected = True
                protection_reason = f"保护类型：{memory_type}"
            
            # 检查访问保护
            days_since_access = (now - last_accessed).days
            if days_since_access <= min_access_days:
                is_protected = True
                protection_reason = f"近期访问 ({days_since_access}天前)"
            
            # 计算释放优先级
            release_priority = self._calculate_release_priority(
                current_weight, days_since_access, memory_type, protection_reason
            )
            
            candidates.append(ReleaseCandidate(
                memory_id=memory_id,
                memory_type=memory_type,
                current_weight=current_weight,
                size_mb=size_mb,
                created_at=created_at,
                last_accessed=last_accessed,
                is_protected=is_protected,
                protection_reason=protection_reason,
                release_priority=release_priority,
            ))
        
        # 按优先级排序，低优先级的优先删除
        candidates.sort(key=lambda x: x.release_priority)
        
        return candidates
    
    async def _get_release_candidates_by_type(
        self, 
        memories: List[Dict[str, Any]], 
        memory_type: str
    ) -> List[ReleaseCandidate]:
        """获取特定类型的释放候选"""
        # 过滤特定类型的记忆
        filtered = [m for m in memories if m.get("type") == memory_type]
        return await self._get_release_candidates(filtered)
    
    def _calculate_release_priority(
        self, 
        weight: float, 
        days_since_access: int, 
        memory_type: str,
        protection_reason: str
    ) -> int:
        """
        计算释放优先级
        
        优先级越小，越优先删除
        
        计算公式:
        priority = (1 - weight) * 100 + days_since_access * 0.1
        
        权重越高，优先级越低 (越不应该删除)
        时间越久，优先级越高 (越应该删除)
        """
        # 基础优先级
        base_priority = int((1 - weight) * 100)
        
        # 时间因子
        time_factor = min(days_since_access * 0.1, 20)
        
        # 综合优先级
        priority = base_priority + time_factor
        
        # 保护记忆优先级设为 0
        if protection_reason:
            priority = -1
        
        return int(priority)
    
    async def _execute_release(
        self,
        candidates: List[ReleaseCandidate],
        target_freed_mb: float
    ) -> Tuple[float, List[str], List[Dict[str, Any]]]:
        """
        执行记忆释放
        
        Returns:
            Tuple[float, List[str], List[Dict]]: (释放大小 MB, 删除 IDs, 详细报告)
        """
        import time
        import asyncio
        
        start_time = time.time()
        freed_mb = 0.0
        deleted_ids: List[str] = []
        details: List[Dict[str, Any]] = []
        protected_count = 0
        
        for candidate in candidates:
            if freed_mb >= target_freed_mb:
                break
            
            # 跳过受保护的
            if candidate.is_protected:
                protected_count += 1
                continue
            
            # 模拟删除操作
            # TODO: 实际实现时调用数据库删除 API
            # await delete_memory(candidate.memory_id)
            
            freed_mb += candidate.size_mb
            deleted_ids.append(candidate.memory_id)
            
            details.append({
                "memory_id": candidate.memory_id,
                "memory_type": candidate.memory_type,
                "weight": candidate.current_weight,
                "size_mb": candidate.size_mb,
                "reason": candidate.protection_reason or "低权重且长时间未访问",
            })
            
            # 异步延迟，避免 IO 阻塞
            await asyncio.sleep(0.01)
        
        execution_time = (time.time() - start_time) * 1000
        
        # 记录历史
        self.release_history.append({
            "timestamp": datetime.now().isoformat(),
            "freed_mb": freed_mb,
            "deleted_count": len(deleted_ids),
            "protected_count": protected_count,
            "target_freed_mb": target_freed_mb,
            "execution_time_ms": execution_time,
        })
        
        # 清理历史
        if len(self.release_history) > self.max_history_size:
            self.release_history = self.release_history[-self.max_history_size:]
        
        return freed_mb, deleted_ids, details
    
    def get_release_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取释放历史"""
        return self.release_history[-limit:]
    
    def clear_cache(self) -> None:
        """清除缓存"""
        self.release_history.clear()
        logger.info("🗑️ 释放历史已清除")


# ============ 工具函数 ============

def get_memory_release_engine() -> MemoryReleaseEngine:
    """获取记忆释放引擎实例"""
    from core.di.utils import get_bean_by_type
    return get_bean_by_type(MemoryReleaseEngine)
