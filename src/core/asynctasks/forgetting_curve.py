#!/usr/bin/env python3
"""
遗忘曲线机制

基于 Ebbinghaus 遗忘曲线模拟记忆遗忘过程

遗忘曲线公式:
保持率 = e^(-t/T)

其中:
- t = 经过时间（天）
- T = 遗忘时间常数（通常 10-30 天）
- e = 自然常数 (~2.718)

当前实现:
- 初始权重：W0 = 1.0
- 随时间衰减：W(t) = W0 * e^(-t/T)
- 当 W(t) < threshold 时，标记为可删除
"""

import math
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.di.decorators import component
from core.observation.logger import get_logger

logger = get_logger(__name__)


# ============ 枚举和配置 ============

class MemoryAction(Enum):
    """记忆处理动作"""
    KEEP = "keep"           # 保持原样
    COMPRESS = "compress"   # 压缩存储
    REVIEW = "review"       # 触发复习
    DELETE = "delete"       # 删除
    ARCHIVE = "archive"     # 归档


class ReviewTrigger(Enum):
    """复习触发条件"""
    SCHEDULED = "scheduled"      # 定期复习
    WEIGHT_LOW = "weight_low"    # 权重过低
    EXPLICIT = "explicit"        # 用户主动复习


# ============ 配置类 ============

@dataclass
class ForgettingCurveConfig:
    """遗忘曲线配置"""
    enabled: bool = True
    time_constant: int = 14          # 遗忘时间常数（天），通常 10-30 天
    minimum_threshold: float = 0.1   # 最低阈值
    review_interval: int = 7         # 复习间隔（天）
    delete_threshold: float = 0.05   # 删除阈值
    compression_threshold: float = 0.3  # 压缩阈值
    archive_threshold: float = 0.2   # 归档阈值
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "time_constant": self.time_constant,
            "minimum_threshold": self.minimum_threshold,
            "review_interval": self.review_interval,
            "delete_threshold": self.delete_threshold,
            "compression_threshold": self.compression_threshold,
            "archive_threshold": self.archive_threshold,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ForgettingCurveConfig':
        """从字典创建配置"""
        return cls(
            enabled=data.get("enabled", True),
            time_constant=data.get("time_constant", 14),
            minimum_threshold=data.get("minimum_threshold", 0.1),
            review_interval=data.get("review_interval", 7),
            delete_threshold=data.get("delete_threshold", 0.05),
            compression_threshold=data.get("compression_threshold", 0.3),
            archive_threshold=data.get("archive_threshold", 0.2),
        )


# ============ 数据模型 ============

@dataclass
class ForgettingCurveInfo:
    """遗忘曲线信息"""
    memory_id: str
    initial_weight: float
    current_weight: float
    days_since_creation: int
    days_since_review: Optional[int]
    next_review_date: Optional[datetime]
    time_constant: int
    estimated_retention: float
    recommended_action: MemoryAction
    action_reason: str
    created_at: datetime
    reviewed_at: Optional[datetime]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "memory_id": self.memory_id,
            "initial_weight": self.initial_weight,
            "current_weight": round(self.current_weight, 4),
            "days_since_creation": self.days_since_creation,
            "days_since_review": self.days_since_review,
            "next_review_date": self.next_review_date.isoformat() if self.next_review_date else None,
            "time_constant": self.time_constant,
            "estimated_retention": round(self.estimated_retention, 4),
            "recommended_action": self.recommended_action.value,
            "action_reason": self.action_reason,
            "created_at": self.created_at.isoformat(),
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
        }


# ============ 遗忘曲线引擎 ============

@component()
class ForgettingCurveEngine:
    """
    遗忘曲线引擎
    
    功能:
    1. 基于 Ebbinghaus 遗忘曲线模拟记忆遗忘过程
    2. 自动评估记忆状态
    3. 推荐处理动作
    4. 触发复习机制
    """
    
    def __init__(self):
        self.config = ForgettingCurveConfig()
        self.cache: Dict[str, ForgettingCurveInfo] = {}
        logger.info("🧠 遗忘曲线引擎初始化完成")
    
    def update_config(self, config_dict: Dict[str, Any]) -> None:
        """更新配置"""
        self.config = ForgettingCurveConfig.from_dict(config_dict)
        logger.info(f"🧠 遗忘曲线配置已更新：{self.config.to_dict()}")
    
    def calculate_forgetting_curve(
        self,
        memory_id: str,
        initial_weight: float,
        created_at: datetime,
        reviewed_at: Optional[datetime] = None
    ) -> ForgettingCurveInfo:
        """
        计算遗忘曲线
        
        Args:
            memory_id: 记忆 ID
            initial_weight: 初始权重
            created_at: 创建时间
            reviewed_at: 最后复习时间
            
        Returns:
            ForgettingCurveInfo: 遗忘曲线信息
        """
        now = datetime.now()
        
        # 计算经过时间
        days_since_creation = (now - created_at).days
        
        # 计算最后复习时间
        days_since_review = None
        if reviewed_at:
            days_since_review = (now - reviewed_at).days
        
        # 计算保持率：R = e^(-t/T)
        t = days_since_creation
        T = self.config.time_constant
        estimated_retention = math.exp(-t / T)
        
        # 计算当前权重
        current_weight = initial_weight * estimated_retention
        
        # 检查是否需要复习
        if reviewed_at:
            days_since_review = (now - reviewed_at).days
            if days_since_review >= self.config.review_interval:
                current_weight = self._apply_review_boost(current_weight, days_since_review)
        else:
            days_since_review = None
        
        # 确定推荐动作
        recommended_action, action_reason = self._determine_action(current_weight, days_since_creation)
        
        # 计算下次复习日期
        next_review_date = None
        if reviewed_at:
            next_review_date = reviewed_at + timedelta(days=self.config.review_interval)
        elif days_since_creation >= 3:
            # 新记忆 3 天后开始需要复习
            next_review_date = created_at + timedelta(days=3)
        
        # 创建信息记录
        info = ForgettingCurveInfo(
            memory_id=memory_id,
            initial_weight=initial_weight,
            current_weight=current_weight,
            days_since_creation=days_since_creation,
            days_since_review=days_since_review,
            next_review_date=next_review_date,
            time_constant=self.config.time_constant,
            estimated_retention=estimated_retention,
            recommended_action=recommended_action,
            action_reason=action_reason,
            created_at=created_at,
            reviewed_at=reviewed_at,
        )
        
        # 缓存
        self.cache[memory_id] = info
        
        logger.debug(f"📉 遗忘曲线计算：{memory_id}, 当前权重={current_weight:.4f}, 动作={recommended_action.value}")
        
        return info
    
    def _apply_review_boost(self, weight: float, days_since_review: int) -> float:
        """应用复习增强"""
        # 如果超过复习间隔且权重过低，触发复习增强
        if days_since_review >= self.config.review_interval and weight < 0.3:
            # 复习增强：权重增加 50%
            boosted_weight = weight * 1.5
            logger.info(f"🧠 触发复习增强：{weight:.4f} → {boosted_weight:.4f}")
            return boosted_weight
        return weight
    
    def _determine_action(self, current_weight: float, days_since_creation: int) -> tuple:
        """
        确定推荐动作
        
        Returns:
            tuple: (action, reason)
        """
        if not self.config.enabled:
            return MemoryAction.KEEP, "遗忘曲线已禁用"
        
        if current_weight >= 1.0 - self.config.minimum_threshold:
            return MemoryAction.KEEP, "权重极高，保持原样"
        elif current_weight >= self.config.archive_threshold:
            return MemoryAction.KEEP, "权重较高，保持原样"
        elif current_weight >= self.config.compression_threshold:
            return MemoryAction.COMPRESS, "权重中等，建议压缩存储"
        elif current_weight >= self.config.delete_threshold:
            return MemoryAction.REVIEW, "权重较低，建议复习"
        else:
            return MemoryAction.DELETE, "权重过低，建议删除"
    
    def apply_forgetting_curve(self, memory: Dict[str, Any]) -> tuple:
        """
        应用遗忘曲线
        
        Args:
            memory: 记忆数据字典
            
        Returns:
            tuple: (action, info)
        """
        # 从记忆数据提取信息
        memory_id = memory.get("id") or memory.get("memory_id")
        initial_weight = memory.get("weight", memory.get("initial_weight", 1.0))
        created_at_str = memory.get("created_at") or memory.get("timestamp")
        reviewed_at_str = memory.get("last_reviewed")
        
        # 解析时间
        try:
            if isinstance(created_at_str, str):
                created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
            else:
                created_at = created_at_str
                
            if reviewed_at_str and isinstance(reviewed_at_str, str):
                reviewed_at = datetime.fromisoformat(reviewed_at_str.replace("Z", "+00:00"))
            else:
                reviewed_at = None
        except Exception as e:
            logger.error(f"⚠️ 解析时间失败：{e}")
            created_at = datetime.now()
            reviewed_at = None
        
        # 计算遗忘曲线
        info = self.calculate_forgetting_curve(memory_id, initial_weight, created_at, reviewed_at)
        
        # 执行动作
        if info.recommended_action == MemoryAction.DELETE:
            logger.info(f"🗑️ 建议删除记忆：{memory_id}, 权重={info.current_weight:.4f}")
        elif info.recommended_action == MemoryAction.REVIEW:
            logger.info(f"📚 建议复习记忆：{memory_id}, 权重={info.current_weight:.4f}")
        elif info.recommended_action == MemoryAction.COMPRESS:
            logger.info(f"📦 建议压缩记忆：{memory_id}, 权重={info.current_weight:.4f}")
        
        return info.recommended_action, info
    
    def trigger_review(self, memory_id: str, boost_factor: float = 1.5) -> bool:
        """
        触发记忆复习
        
        Args:
            memory_id: 记忆 ID
            boost_factor: 增强因子 (默认 1.5)
            
        Returns:
            bool: 是否成功
        """
        if memory_id not in self.cache:
            logger.warning(f"⚠️ 记忆 ID 不存在：{memory_id}")
            return False
        
        info = self.cache[memory_id]
        
        # 应用增强
        new_weight = info.current_weight * boost_factor
        new_weight = min(1.0, new_weight)
        
        # 更新信息
        info.current_weight = new_weight
        info.reviewed_at = datetime.now()
        info.days_since_review = 0
        info.next_review_date = datetime.now() + timedelta(days=self.config.review_interval)
        
        logger.info(f"📚 复习记忆：{memory_id}, 权重={info.current_weight:.4f}")
        
        return True
    
    def get_all_pending_reviews(self, max_results: int = 100) -> List[ForgettingCurveInfo]:
        """获取所有需要复习的记忆"""
        pending = []
        now = datetime.now()
        
        for info in self.cache.values():
            if info.next_review_date and info.next_review_date <= now:
                pending.append(info)
            elif info.days_since_review and info.days_since_review >= self.config.review_interval:
                pending.append(info)
        
        # 按权重排序，低权重的优先
        pending.sort(key=lambda x: x.current_weight)
        
        return pending[:max_results]
    
    def clear_cache(self) -> None:
        """清除缓存"""
        self.cache.clear()
        logger.info("🧠 遗忘曲线缓存已清除")


# ============ 工具函数 ============

def get_forgetting_curve_engine() -> ForgettingCurveEngine:
    """获取遗忘曲线引擎实例"""
    from core.di.utils import get_bean_by_type
    return get_bean_by_type(ForgettingCurveEngine)
