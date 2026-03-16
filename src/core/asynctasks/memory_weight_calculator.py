#!/usr/bin/env python3
"""
记忆权重计算模块

功能：
1. 多维度计算记忆权重（时间衰减、交互频率、用户反馈、情感强度、重要性标记）
2. 支持权重调整因子
3. 生成权重等级分类

权重计算公式:
W = R×0.3 + F×0.25 + B×0.2 + S×0.15 + I×0.1

其中:
- R: Recency Score (时间权重，0-30%)
- F: Frequency Score (交互频率权重，0-25%)
- B: Feedback Score (用户反馈权重，0-20%)
- S: Sentiment Score (情感强度权重，0-15%)
- I: Importance Score (重要性标记，0-10%)
"""

import math
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.di.decorators import component
from core.observation.logger import get_logger

logger = get_logger(__name__)


# ============ 枚举和配置 ============

class WeightLevel(Enum):
    """权重等级"""
    CRITICAL = (0.9, 1.0, "重要记忆 - 长期存储，高优先级")
    HIGH = (0.7, 0.9, "高权重记忆 - 长期存储")
    MEDIUM = (0.5, 0.7, "一般记忆 - 正常存储")
    LOW = (0.3, 0.5, "次要记忆 - 定期压缩")
    MINIMAL = (0.0, 0.3, "不重要 - 进入遗忘曲线")
    
    def __init__(self, min_score: float, max_score: float, description: str):
        self.min_score = min_score
        self.max_score = max_score
        self.description = description
    
    @classmethod
    def from_score(cls, score: float) -> 'WeightLevel':
        """根据分数返回权重等级"""
        for level in cls:
            if level.min_score <= score < level.max_score:
                return level
        return cls.MINIMAL if score < 0.3 else cls.CRITICAL


class AdjustmentFactor(Enum):
    """权重调整因子"""
    TIME_DECAY = (-0.1, "时间衰减 -10%/天")
    USER_FEEDBACK_POSITIVE = (0.2, "用户正面反馈 +0.2")
    USER_FEEDBACK_NEGATIVE = (-0.1, "用户负面反馈 -0.1")
    REVIEW_OPERATION = (0.1, "定期复习 +0.1")
    ERROR_CORRECTION = (-0.2, "发现错误 -0.2")
    ASSOCIATION_ENHANCEMENT = (0.1, "建立新关联 +0.1")
    
    def __init__(self, adjustment: float, description: str):
        self.adjustment = adjustment
        self.description = description


# ============ 数据模型 ============

@dataclass
class MemoryWeight:
    """记忆权重信息"""
    memory_id: str
    initial_weight: float  # 初始权重 (0-1)
    current_weight: float  # 当前权重 (0-1)
    weight_level: WeightLevel
    component_scores: Dict[str, float]  # 各维度得分
    adjustment_history: list  # 调整历史
    created_at: datetime
    updated_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "memory_id": self.memory_id,
            "initial_weight": round(self.initial_weight, 3),
            "current_weight": round(self.current_weight, 3),
            "weight_level": self.weight_level.name,
            "weight_level_description": self.weight_level.description,
            "component_scores": {k: round(v, 3) for k, v in self.component_scores.items()},
            "adjustment_history": self.adjustment_history[-10:],  # 只保留最近 10 条
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


# ============ 权重计算器 ============

@component()
class WeightCalculator:
    """
    记忆权重计算器
    
    职责：
    1. 多维度计算记忆权重
    2. 应用时间衰减
    3. 支持权重调整
    """
    
    # 权重计算维度配置
    WEIGHT_DIMENSIONS = {
        "recency": 0.30,      # 时间衰减 (30%)
        "frequency": 0.25,    # 交互频率 (25%)
        "feedback": 0.20,     # 用户反馈 (20%)
        "sentiment": 0.15,    # 情感强度 (15%)
        "importance": 0.10,   # 重要性标记 (10%)
    }
    
    # 默认权重
    DEFAULT_WEIGHT = 1.0
    
    # 时间衰减参数
    INITIAL_WEIGHT = 1.0
    DAILY_DECAY_RATE = 0.10  # 每天衰减 10%
    
    def __init__(self):
        self.weight_cache: Dict[str, MemoryWeight] = {}
        logger.info("🧮 权重计算器初始化完成")
    
    def calculate_weight(
        self,
        memory_id: str,
        created_at: datetime,
        last_accessed: Optional[datetime] = None,
        access_count: int = 0,
        user_feedback: Optional[str] = None,
        sentiment_score: Optional[float] = None,
        importance_marked: bool = False,
        **kwargs
    ) -> MemoryWeight:
        """
        计算记忆权重
        
        Args:
            memory_id: 记忆 ID
            created_at: 创建时间
            last_accessed: 最后访问时间
            access_count: 访问次数
            user_feedback: 用户反馈 (positive/negative/none)
            sentiment_score: 情感强度 (0-1)
            importance_marked: 是否标记为重要
            
        Returns:
            MemoryWeight: 权重信息
        """
        logger.debug(f"🧮 计算记忆权重：{memory_id}")
        
        now = datetime.now()
        
        # 计算各维度得分
        recency_score = self._calculate_recency_score(created_at, last_accessed)
        frequency_score = self._calculate_frequency_score(access_count)
        feedback_score = self._calculate_feedback_score(user_feedback)
        sentiment_score = self._calculate_sentiment_score(sentiment_score)
        importance_score = self._calculate_importance_score(importance_marked)
        
        # 计算综合权重
        raw_weight = (
            recency_score * self.WEIGHT_DIMENSIONS["recency"] +
            frequency_score * self.WEIGHT_DIMENSIONS["frequency"] +
            feedback_score * self.WEIGHT_DIMENSIONS["feedback"] +
            sentiment_score * self.WEIGHT_DIMENSIONS["sentiment"] +
            importance_score * self.WEIGHT_DIMENSIONS["importance"]
        )
        
        # 应用时间衰减
        weight = self._apply_time_decay(raw_weight, created_at, now)
        
        # 创建权重记录
        memory_weight = MemoryWeight(
            memory_id=memory_id,
            initial_weight=raw_weight,
            current_weight=min(1.0, max(0.0, weight)),
            weight_level=WeightLevel.from_score(weight),
            component_scores={
                "recency": recency_score,
                "frequency": frequency_score,
                "feedback": feedback_score,
                "sentiment": sentiment_score,
                "importance": importance_score,
            },
            adjustment_history=[],
            created_at=created_at,
            updated_at=now,
        )
        
        # 缓存
        self.weight_cache[memory_id] = memory_weight
        
        logger.debug(f"📊 权重计算完成：{memory_id}, 权重={weight:.3f}, 等级={memory_weight.weight_level.name}")
        
        return memory_weight
    
    def _calculate_recency_score(self, created_at: datetime, last_accessed: Optional[datetime]) -> float:
        """计算时间权重 (0-1, 越新的记忆权重越高)"""
        now = datetime.now()
        
        # 如果 recently created (< 1 天)，给高分
        if (now - created_at).days <= 1:
            return 1.0
        
        # 如果 recently accessed (< 7 天)，给高分
        if last_accessed and (now - last_accessed).days <= 7:
            return 0.9
        
        # 计算衰减
        age_days = (now - created_at).days
        if age_days <= 7:
            return 1.0 - (age_days / 7) * 0.3
        elif age_days <= 30:
            return 0.7 - ((age_days - 7) / 23) * 0.4
        else:
            return 0.3
    
    def _calculate_frequency_score(self, access_count: int) -> float:
        """计算交互频率权重 (0-1, 访问越多权重越高)"""
        if access_count == 0:
            return 0.3
        elif access_count < 5:
            return 0.5
        elif access_count < 10:
            return 0.7
        elif access_count < 20:
            return 0.85
        else:
            return 1.0
    
    def _calculate_feedback_score(self, user_feedback: Optional[str]) -> float:
        """计算用户反馈权重 (0-1)"""
        if user_feedback == "positive":
            return 1.0
        elif user_feedback == "negative":
            return 0.2
        else:
            return 0.5
    
    def _calculate_sentiment_score(self, sentiment_score: Optional[float]) -> float:
        """计算情感强度权重 (0-1)"""
        if sentiment_score is None:
            return 0.5
        return sentiment_score
    
    def _calculate_importance_score(self, importance_marked: bool) -> float:
        """计算重要性标记权重 (0-1)"""
        return 1.0 if importance_marked else 0.0
    
    def _apply_time_decay(self, weight: float, created_at: datetime, now: datetime) -> float:
        """应用时间衰减"""
        days_since_creation = (now - created_at).days
        decay_factor = math.exp(-days_since_creation * self.DAILY_DECAY_RATE)
        return weight * decay_factor
    
    def adjust_weight(
        self,
        memory_id: str,
        factor: AdjustmentFactor,
        reason: str = ""
    ) -> Optional[MemoryWeight]:
        """
        调整记忆权重
        
        Args:
            memory_id: 记忆 ID
            factor: 调整因子
            reason: 调整原因
            
        Returns:
            MemoryWeight: 更新后的权重信息，不存在返回 None
        """
        if memory_id not in self.weight_cache:
            logger.warning(f"⚠️ 记忆 ID 不存在：{memory_id}")
            return None
        
        memory_weight = self.weight_cache[memory_id]
        old_weight = memory_weight.current_weight
        
        # 应用调整
        new_weight = old_weight + factor.adjustment
        new_weight = min(1.0, max(0.0, new_weight))
        
        # 更新记录
        memory_weight.current_weight = new_weight
        memory_weight.weight_level = WeightLevel.from_score(new_weight)
        memory_weight.updated_at = datetime.now()
        
        # 记录调整历史
        memory_weight.adjustment_history.append({
            "timestamp": datetime.now().isoformat(),
            "factor": factor.name,
            "adjustment": factor.adjustment,
            "old_weight": round(old_weight, 3),
            "new_weight": round(new_weight, 3),
            "reason": reason,
        })
        
        logger.info(f"⚖️ 权重调整：{memory_id}, {factor.description}, {old_weight:.3f} → {new_weight:.3f}")
        
        return memory_weight
    
    def get_weight(self, memory_id: str) -> Optional[MemoryWeight]:
        """获取记忆权重"""
        if memory_id in self.weight_cache:
            return self.weight_cache[memory_id]
        return None
    
    def clear_cache(self) -> None:
        """清除缓存"""
        self.weight_cache.clear()
        logger.info("🧮 权重缓存已清除")


# ============ 工具函数 ============

def get_weight_calculator() -> WeightCalculator:
    """获取权重计算器实例"""
    from core.di.utils import get_bean_by_type
    return get_bean_by_type(WeightCalculator)
