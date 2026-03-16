#!/usr/bin/env python3
"""
记忆错误修正机制

功能：
1. 检测记忆中的逻辑冲突、事实冲突、时间线冲突
2. 自动修正可处理的冲突
3. 标记需要人工检查的冲突
4. 跟踪修正历史和置信度

错误检测类型：
- 逻辑冲突：记忆内部逻辑矛盾
- 事实冲突：与新信息矛盾
- 时间线冲突：时间顺序错误
- 权重异常：权重不合理
"""

import math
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

class ErrorType(Enum):
    """错误类型"""
    LOGICAL_CONFLICT = "logical_conflict"      # 逻辑冲突
    FACTUAL_CONFLICT = "factual_conflict"       # 事实冲突
    TIMELINE_CONFLICT = "timeline_conflict"     # 时间线冲突
    WEIGHT_ANOMALY = "weight_anomaly"           # 权重异常
    DUPLICATE = "duplicate"                     # 重复记忆
    ORPHAN_NODE = "orphan_node"                 # 孤立节点


class CorrectionStatus(Enum):
    """修正状态"""
    PENDING = "pending"           # 待处理
    AUTO_CORRECTED = "auto_corrected"  # 自动修正
    MANUAL_REVIEW = "manual_review"    # 需要人工检查
    REJECTED = "rejected"         # 拒绝修正


# ============ 配置类 ============

@dataclass
class ErrorCorrectionConfig:
    """错误修正配置"""
    auto_correc_threshold: float = 0.8   # 自动修正阈值 (0-1)
    conflict_similarity_threshold: float = 0.8  # 冲突相似度阈值
    review_required_threshold: float = 0.6  # 需要审查的阈值
    max_conflict_age_days: int = 30       # 最大冲突保留天数
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "auto_correction_threshold": self.auto_correction_threshold,
            "conflict_similarity_threshold": self.conflict_similarity_threshold,
            "review_required_threshold": self.review_required_threshold,
            "max_conflict_age_days": self.max_conflict_age_days,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ErrorCorrectionConfig':
        """从字典创建配置"""
        return cls(
            auto_correction_threshold=data.get("auto_correction_threshold", 0.8),
            conflict_similarity_threshold=data.get("conflict_similarity_threshold", 0.8),
            review_required_threshold=data.get("review_required_threshold", 0.6),
            max_conflict_age_days=data.get("max_conflict_age_days", 30),
        )


# ============ 数据模型 ============

@dataclass
class ConflictInfo:
    """冲突信息"""
    conflict_id: str
    memory_id: str
    error_type: ErrorType
    confidence: float  # 冲突置信度 (0-1)
    description: str
    status: CorrectionStatus
    correction_applied: Optional[Dict[str, Any]] = None
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "conflict_id": self.conflict_id,
            "memory_id": self.memory_id,
            "error_type": self.error_type.value,
            "confidence": round(self.confidence, 3),
            "description": self.description,
            "status": self.status.value,
            "correction_applied": self.correction_applied,
            "reviewed_by": self.reviewed_by,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class CorrectionInfo:
    """修正信息"""
    correction_id: str
    memory_id: str
    original_weight: float
    new_weight: float
    correction_type: str
    confidence: float
    before_state: Dict[str, Any]
    after_state: Dict[str, Any]
    performed_at: datetime
    performed_by: str  # "auto" or user ID
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "correction_id": self.correction_id,
            "memory_id": self.memory_id,
            "original_weight": self.original_weight,
            "new_weight": self.new_weight,
            "correction_type": self.correction_type,
            "confidence": round(self.confidence, 3),
            "before_state": self.before_state,
            "after_state": self.after_state,
            "performed_at": self.performed_at.isoformat(),
            "performed_by": self.performed_by,
        }


# ============ 错误修正引擎 ============

@component()
class ErrorCorrectionEngine:
    """
    记忆错误修正引擎
    
    功能：
    1. 检测记忆中的错误
    2. 自动修正可处理的错误
    3. 标记需要人工检查的冲突
    4. 跟踪修正历史和置信度
    """
    
    def __init__(self):
        self.config = ErrorCorrectionConfig()
        self.conflicts: Dict[str, ConflictInfo] = {}
        self.correction_history: List[CorrectionInfo] = []
        self.max_history_size = 1000
        logger.info("🔧 错误修正引擎初始化完成")
    
    def update_config(self, config_dict: Dict[str, Any]) -> None:
        """更新配置"""
        self.config = ErrorCorrectionConfig.from_dict(config_dict)
        logger.info(f"🔧 错误修正配置已更新")
    
    def detect_errors(
        self,
        new_memory: Dict[str, Any],
        existing_memories: List[Dict[str, Any]]
    ) -> List[ConflictInfo]:
        """
        检测新记忆与现有记忆的冲突
        
        Args:
            new_memory: 新记忆数据
            existing_memories: 现有记忆列表
            
        Returns:
            List[ConflictInfo]: 检测到的冲突列表
        """
        conflicts = []
        new_memory_id = new_memory.get("id") or new_memory.get("memory_id")
        
        logger.info(f"🔍 检测记忆冲突：{new_memory_id}, 对比 {len(existing_memories)} 条现有记忆")
        
        # 1. 检测逻辑冲突
        logical_conflicts = self._detect_logical_conflicts(new_memory, existing_memories)
        conflicts.extend(logical_conflicts)
        
        # 2. 检测事实冲突
        factual_conflicts = self._detect_factual_conflicts(new_memory, existing_memories)
        conflicts.extend(factual_conflicts)
        
        # 3. 检测时间线冲突
        timeline_conflicts = self._detect_timeline_conflicts(new_memory, existing_memories)
        conflicts.extend(timeline_conflicts)
        
        # 4. 检测重复记忆
        duplicate_conflicts = self._detect_duplicates(new_memory, existing_memories)
        conflicts.extend(duplicate_conflicts)
        
        # 记录所有冲突
        for conflict in conflicts:
            self.conflicts[conflict.conflict_id] = conflict
        
        logger.info(f"🔍 检测完成：发现 {len(conflicts)} 个冲突")
        
        return conflicts
    
    def _detect_logical_conflicts(
        self,
        new_memory: Dict[str, Any],
        existing_memories: List[Dict[str, Any]]
    ) -> List[ConflictInfo]:
        """检测逻辑冲突"""
        conflicts = []
        
        # TODO: 实现逻辑冲突检测
        # 检查记忆内部是否有逻辑矛盾
        # 例如："昨天去了北京" 和 "今天去了上海" 但时间戳相同
        
        # 简化版本：检查时间戳一致性
        for existing in existing_memories:
            existing_id = existing.get("id") or existing.get("memory_id")
            
            new_time = new_memory.get("timestamp") or new_memory.get("created_at")
            existing_time = existing.get("timestamp") or existing.get("created_at")
            
            if new_time and existing_time and new_time == existing_time:
                # 同一时间戳但不同的内容，可能是逻辑冲突
                conflict = ConflictInfo(
                    conflict_id=f"conflict_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(conflicts)+1:04d}",
                    memory_id=existing_id,
                    error_type=ErrorType.LOGICAL_CONFLICT,
                    confidence=0.7,
                    description=f"时间戳相同但内容不同：{existing_id}",
                    status=CorrectionStatus.PENDING,
                    created_at=datetime.now(),
                )
                conflicts.append(conflict)
        
        return conflicts
    
    def _detect_factual_conflicts(
        self,
        new_memory: Dict[str, Any],
        existing_memories: List[Dict[str, Any]]
    ) -> List[ConflictInfo]:
        """检测事实冲突"""
        conflicts = []
        new_memory_id = new_memory.get("id") or new_memory.get("memory_id")
        
        # 简化版本：基于语义相似度检测事实冲突
        # TODO: 实际实现时应该使用嵌入向量计算相似度
        
        for existing in existing_memories:
            existing_id = existing.get("id") or existing.get("memory_id")
            
            # 如果 ID 相同但内容不同，是事实冲突
            if existing_id == new_memory_id:
                conflict = ConflictInfo(
                    conflict_id=f"conflict_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(conflicts)+1:04d}",
                    memory_id=existing_id,
                    error_type=ErrorType.FACTUAL_CONFLICT,
                    confidence=0.9,
                    description=f"相同 ID 的内容更新冲突",
                    status=CorrectionStatus.AUTO_CORRECTED,
                    correction_applied={"action": "use_latest", "new_id": existing_id},
                    created_at=datetime.now(),
                )
                conflicts.append(conflict)
            
            # 检查内容相似度 (简化版本)
            new_content = str(new_memory.get("content", ""))
            existing_content = str(existing.get("content", ""))
            
            if new_content and existing_content and self._calculate_similarity(new_content, existing_content) > self.config.conflict_similarity_threshold:
                # 内容高度相似但 ID 不同，可能是重复或冲突
                if new_content != existing_content:
                    conflict = ConflictInfo(
                        conflict_id=f"conflict_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(conflicts)+1:04d}",
                        memory_id=existing_id,
                        error_type=ErrorType.FACTUAL_CONFLICT,
                        confidence=0.75,
                        description=f"语义相似但内容不同：相似度={self._calculate_similarity(new_content, existing_content):.2f}",
                        status=CorrectionStatus.PENDING,
                        created_at=datetime.now(),
                    )
                    conflicts.append(conflict)
        
        return conflicts
    
    def _detect_timeline_conflicts(
        self,
        new_memory: Dict[str, Any],
        existing_memories: List[Dict[str, Any]]
    ) -> List[ConflictInfo]:
        """检测时间线冲突"""
        conflicts = []
        new_memory_id = new_memory.get("id") or new_memory.get("memory_id")
        
        for existing in existing_memories:
            existing_id = existing.get("id") or existing.get("memory_id")
            
            # 检查时间戳顺序
            new_time = new_memory.get("timestamp") or new_memory.get("created_at")
            existing_time = existing.get("timestamp") or existing.get("created_at")
            
            if new_time and existing_time:
                try:
                    # 解析时间戳
                    if isinstance(new_time, str):
                        new_dt = datetime.fromisoformat(new_time.replace("Z", "+00:00"))
                    else:
                        new_dt = new_time
                    
                    if isinstance(existing_time, str):
                        existing_dt = datetime.fromisoformat(existing_time.replace("Z", "+00:00"))
                    else:
                        existing_dt = existing_time
                    
                    # 如果新记忆的时间早于旧记忆，可能是时间线错误
                    if new_dt < existing_dt:
                        conflict = ConflictInfo(
                            conflict_id=f"conflict_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(conflicts)+1:04d}",
                            memory_id=existing_id,
                            error_type=ErrorType.TIMELINE_CONFLICT,
                            confidence=0.6,
                            description=f"新记忆时间早于旧记忆：{new_dt} vs {existing_dt}",
                            status=CorrectionStatus.PENDING,
                            created_at=datetime.now(),
                        )
                        conflicts.append(conflict)
                        
                except Exception as e:
                    logger.warning(f"⚠️ 时间线检测失败：{e}")
        
        return conflicts
    
    def _detect_duplicates(
        self,
        new_memory: Dict[str, Any],
        existing_memories: List[Dict[str, Any]]
    ) -> List[ConflictInfo]:
        """检测重复记忆"""
        conflicts = []
        new_memory_id = new_memory.get("id") or new_memory.get("memory_id")
        
        for existing in existing_memories:
            existing_id = existing.get("id") or existing.get("memory_id")
            
            if existing_id == new_memory_id:
                # 重复记忆
                conflict = ConflictInfo(
                    conflict_id=f"conflict_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(conflicts)+1:04d}",
                    memory_id=existing_id,
                    error_type=ErrorType.DUPLICATE,
                    confidence=1.0,
                    description=f"检测到重复记忆：{existing_id}",
                    status=CorrectionStatus.AUTO_CORRECTED,
                    correction_applied={"action": "merge", "keep_id": existing_id},
                    created_at=datetime.now(),
                )
                conflicts.append(conflict)
                break
        
        return conflicts
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        计算文本相似度 (简化版本)
        
        实际实现时应该使用嵌入向量计算
        """
        # 简化版本：基于字符相似度
        set1 = set(text1.lower())
        set2 = set(text2.lower())
        
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def apply_correction(
        self,
        conflict_id: str,
        correction_data: Dict[str, Any],
        performed_by: str = "auto"
    ) -> Optional[CorrectionInfo]:
        """
        应用错误修正
        
        Args:
            conflict_id: 冲突 ID
            correction_data: 修正数据
            performed_by: 执行者 ("auto" 或 user ID)
            
        Returns:
            CorrectionInfo: 修正信息，失败返回 None
        """
        if conflict_id not in self.conflicts:
            logger.warning(f"⚠️ 冲突 ID 不存在：{conflict_id}")
            return None
        
        conflict = self.conflicts[conflict_id]
        
        # 执行修正
        memory_id = conflict.memory_id
        correction_type = correction_data.get("type", "unknown")
        
        # TODO: 根据冲突类型应用不同的修正策略
        if conflict.error_type == ErrorType.FACTUAL_CONFLICT:
            # 事实冲突：使用最新内容
            new_weight = max(0.5, conflict.confidence)
            correction_status = CorrectionStatus.AUTO_CORRECTED
            correction_action = "use_latest_content"
            
        elif conflict.error_type == ErrorType.DUPLICATE:
            # 重复记忆：合并
            new_weight = 0.8
            correction_status = CorrectionStatus.AUTO_CORRECTED
            correction_action = "merge_memories"
            
        elif conflict.error_type == ErrorType.LOGICAL_CONFLICT:
            # 逻辑冲突：需要人工检查
            new_weight = 0.3
            correction_status = CorrectionStatus.MANUAL_REVIEW
            correction_action = "manual_review_required"
            
        elif conflict.error_type == ErrorType.TIMELINE_CONFLICT:
            # 时间线冲突：调整时间戳
            new_weight = max(0.5, conflict.confidence)
            correction_status = CorrectionStatus.AUTO_CORRECTED
            correction_action = "adjust_timestamp"
            
        else:
            new_weight = 0.5
            correction_status = CorrectionStatus.MANUAL_REVIEW
            correction_action = "unknown_type"
        
        # 创建修正记录
        correction_id = f"correction_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.correction_history)+1:04d}"
        
        correction_info = CorrectionInfo(
            correction_id=correction_id,
            memory_id=memory_id,
            original_weight=conflict.confidence,
            new_weight=new_weight,
            correction_type=correction_type,
            confidence=conflict.confidence,
            before_state={"status": conflict.status.value, "confidence": conflict.confidence},
            after_state={"status": correction_status.value, "weight": new_weight},
            performed_at=datetime.now(),
            performed_by=performed_by,
        )
        
        # 更新冲突状态
        conflict.status = correction_status
        conflict.correction_applied = {
            "type": correction_action,
            "new_weight": new_weight,
            "confidence": conflict.confidence,
        }
        conflict.updated_at = datetime.now()
        
        # 记录到历史
        self.correction_history.append(correction_info)
        
        # 清理历史
        if len(self.correction_history) > self.max_history_size:
            self.correction_history = self.correction_history[-self.max_history_size:]
        
        logger.info(f"✅ 应用修正：{conflict_id}, 类型：{correction_type}, 权重：{conflict.confidence:.2f} → {new_weight:.2f}")
        
        return correction_info
    
    def get_pending_conflicts(self, max_results: int = 100) -> List[ConflictInfo]:
        """获取待处理的冲突"""
        pending = [
            conflict for conflict in self.conflicts.values()
            if conflict.status == CorrectionStatus.PENDING
        ]
        
        # 按置信度排序，高置信度的优先
        pending.sort(key=lambda x: x.confidence, reverse=True)
        
        return pending[:max_results]
    
    def get_correction_history(
        self,
        memory_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """获取修正历史"""
        if memory_id:
            history = [
                c for c in self.correction_history
                if c.memory_id == memory_id
            ]
        else:
            history = self.correction_history
        
        return [c.to_dict() for c in history[-limit:]]
    
    def get_auto_correctable_conflicts(self) -> List[ConflictInfo]:
        """获取可自动修正的冲突"""
        return [
            conflict for conflict in self.conflicts.values()
            if conflict.status == CorrectionStatus.PENDING and 
               conflict.confidence >= self.config.auto_correction_threshold
        ]
    
    def auto_correct_all(self, performed_by: str = "auto") -> int:
        """
        自动修正所有可修正的冲突
        
        Returns:
            int: 修正的冲突数量
        """
        auto_correctable = self.get_auto_correctable_conflicts()
        
        for conflict in auto_correctable:
            self.apply_correction(conflict.conflict_id, {}, performed_by)
        
        return len(auto_correctable)
    
    def clear_cache(self) -> None:
        """清除缓存"""
        self.conflicts.clear()
        logger.info("🔧 冲突缓存已清除")
    
    def cleanup_old_conflicts(self, max_age_days: int = None) -> int:
        """
        清理旧冲突记录
        
        Args:
            max_age_days: 最大保留天数 (默认使用配置)
            
        Returns:
            int: 清理的冲突数量
        """
        if max_age_days is None:
            max_age_days = self.config.max_conflict_age_days
        
        cutoff_date = datetime.now() - timedelta(days=max_age_days)
        to_remove = []
        
        for conflict_id, conflict in self.conflicts.items():
            if conflict.updated_at < cutoff_date:
                to_remove.append(conflict_id)
        
        for conflict_id in to_remove:
            del self.conflicts[conflict_id]
        
        logger.info(f"🧹 清理了 {len(to_remove)} 条旧冲突记录")
        
        return len(to_remove)


# ============ 工具函数 ============

def get_error_correction_engine() -> ErrorCorrectionEngine:
    """获取错误修正引擎实例"""
    from core.di.utils import get_bean_by_type
    return get_bean_by_type(ErrorCorrectionEngine)
