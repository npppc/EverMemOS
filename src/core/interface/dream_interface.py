#!/usr/bin/env python3
"""
梦境引擎 - 核心接口定义

目标：
1. 定义统一的记忆存储接口
2. 定义统一的记忆查询接口
3. 支持多种存储后端 (EverMemOS, MongoDB, Memory, Neo4j)

架构:
Core Engine + Plugins = 完整功能
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from enum import Enum

# ========================================
# 数据类型定义
# ========================================

class MemoryType(Enum):
    """记忆类型"""
    EPISODIC = "episodic"  # 情景记忆
    SEMANTIC = "semantic"  # 语义记忆
    PROFICIENCY = "proficiency"  # 技能记忆
    PROFILE = "profile"  # 用户画像
    AGENT_CASE = "agent_case"  # 智能体案例


class MemoryStatus(Enum):
    """记忆状态"""
    ACTIVE = "active"  # 活跃
    INACTIVE = "inactive"  # 不活跃
    ARCHIVED = "archived"  # 已归档


class WeightLevel(Enum):
    """权重等级"""
    CRITICAL = "critical"  # 关键 (0.9-1.0)
    HIGH = "high"  # 高 (0.7-0.9)
    MEDIUM = "medium"  # 中 (0.5-0.7)
    LOW = "low"  # 低 (0.3-0.5)
    MINIMAL = "minimal"  # 最低 (0.0-0.3)


@dataclass
class MemoryData:
    """记忆数据结构"""
    id: str
    type: MemoryType
    content: str
    summary: Optional[str] = None
    weight: float = 0.5
    status: MemoryStatus = MemoryStatus.ACTIVE
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if isinstance(self.type, str):
            self.type = MemoryType(self.type)
        if isinstance(self.status, str):
            self.status = MemoryStatus(self.status)
        if isinstance(self.weight, str):
            self.weight = float(self.weight)


@dataclass
class WeightInfo:
    """权重信息"""
    current_weight: float
    weight_level: WeightLevel
    recency_score: float
    frequency_score: float
    feedback_score: float
    sentiment_score: float
    importance_score: float


# ========================================
# 接口定义
# ========================================

class MemoryStore(ABC):
    """记忆存储接口 - 所有存储后端必须实现此接口"""
    
    @abstractmethod
    async def save_memory(self, memory: MemoryData) -> str:
        """
        保存记忆
        
        Args:
            memory: 要保存的记忆对象
            
        Returns:
            memory_id: 记忆 ID
        """
        pass
    
    @abstractmethod
    async def get_memory(self, memory_id: str) -> Optional[MemoryData]:
        """
        获取记忆
        
        Args:
            memory_id: 记忆 ID
            
        Returns:
            记忆对象或 None
        """
        pass
    
    @abstractmethod
    async def delete_memory(self, memory_id: str) -> bool:
        """
        删除记忆
        
        Args:
            memory_id: 记忆 ID
            
        Returns:
            是否成功
        """
        pass
    
    @abstractmethod
    async def list_memories(self, 
                           memory_type: Optional[MemoryType] = None,
                           limit: int = 100,
                           status: Optional[MemoryStatus] = None) -> List[MemoryData]:
        """
        列出记忆
        
        Args:
            memory_type: 记忆类型过滤器
            limit: 返回数量限制
            status: 状态过滤器
            
        Returns:
            记忆列表
        """
        pass
    
    @abstractmethod
    async def update_weight(self, memory_id: str, new_weight: float) -> bool:
        """
        更新记忆权重
        
        Args:
            memory_id: 记忆 ID
            new_weight: 新权重值 (0.0-1.0)
            
        Returns:
            是否成功
        """
        pass


class MemoryIndex(ABC):
    """记忆索引接口 - 支持向量搜索和关键词搜索"""
    
    @abstractmethod
    async def add_index(self, memory_id: str, embedding: List[float]) -> bool:
        """
        添加记忆索引
        
        Args:
            memory_id: 记忆 ID
            embedding: 向量嵌入 (必须指定！)
            
        Returns:
            是否成功
        """
        pass
    
    @abstractmethod
    async def remove_index(self, memory_id: str) -> bool:
        """
        移除记忆索引
        
        Args:
            memory_id: 记忆 ID
            
        Returns:
            是否成功
        """
        pass
    
    @abstractmethod
    async def search_similar(self, 
                            query_embedding: List[float],
                            top_k: int = 10,
                            similarity_threshold: float = 0.8) -> List[tuple]:
        """
        搜索相似记忆
        
        Args:
            query_embedding: 查询向量 (必须指定！)
            top_k: 返回数量
            similarity_threshold: 相似度阈值
            
        Returns:
            [(memory_id, similarity), ...]
        """
        pass
    
    @abstractmethod
    async def search_by_tags(self, 
                            tags: List[str],
                            operator: str = "AND",
                            limit: int = 20) -> List[MemoryData]:
        """
        按标签搜索
        
        Args:
            tags: 标签列表
            operator: "AND" or "OR"
            limit: 返回数量
            
        Returns:
            记忆列表
        """
        pass


class MemoryQuery(ABC):
    """记忆查询接口 - 高级查询功能"""
    
    @abstractmethod
    async def query_memories(self, 
                            filters: Dict[str, Any],
                            limit: int = 100) -> List[MemoryData]:
        """
        查询记忆
        
        Args:
            filters: 查询条件
                - type: MemoryType
                - status: MemoryStatus
                - weight_min: float
                - weight_max: float
                - tags: List[str]
                - created_after: datetime
                - created_before: datetime
                - custom: Dict[str, Any]
                
        Returns:
            记忆列表
        """
        pass
    
    @abstractmethod
    async def get_weights(self, memory_ids: List[str]) -> Dict[str, WeightInfo]:
        """
        批量获取权重信息
        
        Args:
            memory_ids: 记忆 ID 列表
            
        Returns:
            {memory_id: WeightInfo, ...}
        """
        pass
    
    @abstractmethod
    async def calculate_similarity(self, 
                                  memory1_id: str,
                                  memory2_id: str) -> float:
        """
        计算两个记忆之间的相似度
        
        Args:
            memory1_id: 记忆 ID 1
            memory2_id: 记忆 ID 2
            
        Returns:
            相似度 (0.0-1.0)
        """
        pass


class EmbeddingProvider(ABC):
    """向量嵌入提供者接口"""
    
    @abstractmethod
    async def embed_text(self, text: str) -> List[float]:
        """
        文本转向量嵌入
        
        Args:
            text: 要嵌入的文本
            
        Returns:
            向量列表 (维数根据模型而定)
        """
        pass
    
    @abstractmethod
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        批量文本转向量嵌入
        
        Args:
            texts: 文本列表
            
        Returns:
            向量列表
        """
        pass


# ========================================
# 工厂模式 - 创建实现
# ========================================

class MemoryStoreFactory:
    """记忆存储工厂 - 创建不同的存储后端"""
    
    _stores = {}  # 注册表
    
    @classmethod
    def register_store(cls, name: str, store_class: type):
        """注册存储后端"""
        cls._stores[name] = store_class
    
    @classmethod
    def create(cls, name: str, **kwargs) -> MemoryStore:
        """
        创建存储后端实例
        
        Args:
            name: 存储后端名称
            **kwargs: 构造参数
            
        Returns:
            MemoryStore 实例
        """
        if name not in cls._stores:
            raise ValueError(f"Unknown store: {name}. Available: {list(cls._stores.keys())}")
        
        return cls._stores[name](**kwargs)


class MemoryIndexFactory:
    """记忆索引工厂"""
    
    _indexes = {}
    
    @classmethod
    def register_index(cls, name: str, index_class: type):
        """注册索引后端"""
        cls._indexes[name] = index_class
    
    @classmethod
    def create(cls, name: str, **kwargs) -> MemoryIndex:
        """
        创建索引后端实例
        
        Args:
            name: 索引后端名称
            **kwargs: 构造参数
            
        Returns:
            MemoryIndex 实例
        """
        if name not in cls._indexes:
            raise ValueError(f"Unknown index: {name}. Available: {list(cls._indexes.keys())}")
        
        return cls._indexes[name](**kwargs)


# ========================================
# 配置管理
# ========================================

@dataclass
class DreamEngineConfig:
    """梦境引擎配置"""
    
    # 核心配置
    core_config: Dict[str, Any] = field(default_factory=dict)
    
    # 权重配置
    weight_config: Dict[str, Any] = field(default_factory=lambda: {
        "recency_weight": 0.3,
        "frequency_weight": 0.25,
        "feedback_weight": 0.2,
        "sentiment_weight": 0.15,
        "importance_weight": 0.1,
        "time_decay_rate": 0.1,
    })
    
    # 遗忘曲线配置
    forgetting_curve_config: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": True,
        "time_constant": 14,  # 天
        "minimum_threshold": 0.1,
        "review_interval": 7,  # 天
        "delete_threshold": 0.05,
    })
    
    # 错误修正配置
    error_correction_config: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": True,
        "auto_correction_threshold": 0.8,
        "conflict_detection_modes": ["factual", "duplicate"],
    })
    
    # 记忆释放配置
    memory_release_config: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": True,
        "max_total_size_mb": 1024,  # 1GB
        "strategy": "weighted_forgetting",
        "protected_types": ["profile", "proficiency"],
        "priority_threshold": 0.9,
    })
    
    # 梦境调度配置
    dream_scheduler_config: Dict[str, Any] = field(default_factory=lambda: {
        "review_interval_minutes": 60,
        "integration_interval_minutes": 240,
        "association_interval_minutes": 1440,
        "execution_window_start": "03:00",
        "execution_window_end": "06:00",
    })
    
    @classmethod
    def default(cls) -> 'DreamEngineConfig':
        """默认配置"""
        return cls()


# ========================================
# 日志工具
# ========================================

class DreamLogger:
    """梦境引擎日志工具"""
    
    @staticmethod
    def info(msg: str):
        print(f"[{datetime.now()}] [INFO] {msg}")
    
    @staticmethod
    def warning(msg: str):
        print(f"[{datetime.now()}] [WARNING] {msg}")
    
    @staticmethod
    def error(msg: str):
        print(f"[{datetime.now()}] [ERROR] {msg}")
    
    @staticmethod
    def debug(msg: str):
        print(f"[{datetime.now()}] [DEBUG] {msg}")


# ========================================
# 导出
# ========================================

__all__ = [
    # 数据类型
    "MemoryType",
    "MemoryStatus", 
    "WeightLevel",
    "MemoryData",
    "WeightInfo",
    
    # 接口
    "MemoryStore",
    "MemoryIndex",
    "MemoryQuery",
    "EmbeddingProvider",
    
    # 工厂
    "MemoryStoreFactory",
    "MemoryIndexFactory",
    
    # 配置
    "DreamEngineConfig",
    
    # 工具
    "DreamLogger",
]
