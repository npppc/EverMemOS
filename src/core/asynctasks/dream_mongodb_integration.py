#!/usr/bin/env python3
"""
梦境引擎 MongoDB 集成模块

功能:
1. 连接 MongoDB 存储
2. 存储记忆权重信息
3. 存储遗忘曲线信息
4. 存储冲突记录
5. 存储记忆释放历史
6. 与 EverMemOS 记忆层集成

依赖:
- pymongo
- EverMemOS MemCell 数据模型
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.di.decorators import component
from core.observation.logger import get_logger

logger = get_logger(__name__)


# ============ 数据模型 ============

@dataclass
class WeightDocument:
    """权重存储文档"""
    memory_id: str
    current_weight: float
    initial_weight: float
    weight_level: str
    component_scores: Dict[str, float]
    last_calculated: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "memory_id": self.memory_id,
            "current_weight": self.current_weight,
            "initial_weight": self.initial_weight,
            "weight_level": self.weight_level,
            "component_scores": self.component_scores,
            "last_calculated": self.last_calculated.isoformat(),
            "_id": self.memory_id,  # 使用 memory_id 作为 ID
        }


@dataclass
class ForgettingDocument:
    """遗忘曲线存储文档"""
    memory_id: str
    initial_weight: float
    current_weight: float
    days_since_creation: int
    days_since_review: Optional[int]
    next_review_date: Optional[str]
    time_constant: int
    estimated_retention: float
    recommended_action: str
    reviewed_at: Optional[str]
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "memory_id": self.memory_id,
            "initial_weight": self.initial_weight,
            "current_weight": self.current_weight,
            "days_since_creation": self.days_since_creation,
            "days_since_review": self.days_since_review,
            "next_review_date": self.next_review_date,
            "time_constant": self.time_constant,
            "estimated_retention": self.estimated_retention,
            "recommended_action": self.recommended_action,
            "reviewed_at": self.reviewed_at,
            "created_at": self.created_at.isoformat(),
            "_id": self.memory_id,
        }


@dataclass
class ConflictDocument:
    """冲突存储文档"""
    conflict_id: str
    memory_id: str
    error_type: str
    confidence: float
    description: str
    status: str
    correction_applied: Optional[Dict[str, Any]]
    reviewed_by: Optional[str]
    reviewed_at: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "conflict_id": self.conflict_id,
            "memory_id": self.memory_id,
            "error_type": self.error_type,
            "confidence": self.confidence,
            "description": self.description,
            "status": self.status,
            "correction_applied": self.correction_applied,
            "reviewed_by": self.reviewed_by,
            "reviewed_at": self.reviewed_at,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "_id": self.conflict_id,
        }


@dataclass
class ReleaseDocument:
    """释放历史记录文档"""
    release_id: str
    strategy: str
    total_candidates: int
    protected_count: int
    deleted_count: int
    total_freed_mb: float
    execution_time_ms: float
    details: List[Dict[str, Any]]
    executed_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "release_id": self.release_id,
            "strategy": self.strategy,
            "total_candidates": self.total_candidates,
            "protected_count": self.protected_count,
            "deleted_count": self.deleted_count,
            "total_freed_mb": self.total_freed_mb,
            "execution_time_ms": self.execution_time_ms,
            "details": self.details,
            "executed_at": self.executed_at.isoformat(),
            "_id": self.release_id,
        }


# ============ MongoDB 集成引擎 ============

@component()
class DreamEngineMongoDBIntegration:
    """
    梦境引擎 MongoDB 集成
    
    功能:
    1. 连接 MongoDB
    2. 存储权重信息
    3. 存储遗忘曲线信息
    4. 存储冲突记录
    5. 存储释放历史
    """
    
    # 数据库集合名称
    COLLECTIONS = {
        "weights": "dream_weights",
        "forgetting": "dream_forgetting",
        "conflicts": "dream_conflicts",
        "releases": "dream_releases",
    }
    
    def __init__(self, mongodb_uri: str = "mongodb://localhost:27017", 
                 database_name: str = "evermemos_dream"):
        self.mongodb_uri = mongodb_uri
        self.database_name = database_name
        
        # 数据库连接
        self.client = None
        self.db = None
        
        # 集合引用
        self.weights_collection = None
        self.forgetting_collection = None
        self.conflicts_collection = None
        self.releases_collection = None
        
        logger.info("🗄️  MongoDB 集成初始化完成")
    
    async def connect(self) -> bool:
        """
        连接 MongoDB
        
        Returns:
            bool: 是否成功
        """
        try:
            from pymongo import MongoClient, AsyncMongoClient
            from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
            
            logger.info(f"🗄️  正在连接 MongoDB: {self.mongodb_uri}")
            
            # 使用异步客户端
            self.client = AsyncMongoClient(self.mongodb_uri, serverSelectionTimeoutMS=5000)
            await self.client.admin.command("ping")
            
            self.db = self.client[self.database_name]
            
            # 初始化集合引用
            self.weights_collection = self.db[self.COLLECTIONS["weights"]]
            self.forgetting_collection = self.db[self.COLLECTIONS["forgetting"]]
            self.conflicts_collection = self.db[self.COLLECTIONS["conflicts"]]
            self.releases_collection = self.db[self.COLLECTIONS["releases"]]
            
            # 创建索引
            await self._create_indexes()
            
            logger.info(f"✅ 连接成功，数据库：{self.database_name}")
            return True
            
        except ImportError:
            logger.warning("⚠️ pymongo 未安装，使用内存模式")
            return False
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.warning(f"⚠️ MongoDB 连接失败：{e}，使用内存模式")
            return False
        except Exception as e:
            logger.error(f"❌ 连接失败：{e}")
            return False
    
    async def _create_indexes(self) -> None:
        """创建数据库索引"""
        try:
            # 权重索引
            await self.weights_collection.create_index("memory_id", unique=True)
            await self.weights_collection.create_index("weight_level")
            await self.weights_collection.create_index("current_weight")
            
            # 遗忘曲线索引
            await self.forgetting_collection.create_index("memory_id", unique=True)
            await self.forgetting_collection.create_index("recommended_action")
            await self.forgetting_collection.create_index("current_weight")
            
            # 冲突索引
            await self.conflicts_collection.create_index("conflict_id", unique=True)
            await self.conflicts_collection.create_index("memory_id")
            await self.conflicts_collection.create_index("status")
            await self.conflicts_collection.create_index("created_at")
            
            # 释放历史索引
            await self.releases_collection.create_index("executed_at", descending=True)
            await self.releases_collection.create_index("strategy")
            
            logger.info("✅ 索引创建完成")
            
        except Exception as e:
            logger.warning(f"⚠️ 索引创建失败：{e}")
    
    async def disconnect(self) -> None:
        """断开连接"""
        if self.client:
            self.client.close()
            logger.info("🗄️ MongoDB 连接已关闭")
    
    # ====== 权重存储 ==========
    
    async def save_weight(self, weight_doc: WeightDocument) -> bool:
        """保存权重信息"""
        try:
            await self.weights_collection.update_one(
                {"memory_id": weight_doc.memory_id},
                {"$set": weight_doc.to_dict()},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"❌ 保存权重失败：{e}")
            return False
    
    async def get_weight(self, memory_id: str) -> Optional[WeightDocument]:
        """获取权重信息"""
        try:
            doc = await self.weights_collection.find_one({"memory_id": memory_id})
            if doc:
                return WeightDocument(
                    memory_id=doc["memory_id"],
                    current_weight=doc["current_weight"],
                    initial_weight=doc["initial_weight"],
                    weight_level=doc["weight_level"],
                    component_scores=doc["component_scores"],
                    last_calculated=datetime.fromisoformat(doc["last_calculated"]),
                )
            return None
        except Exception as e:
            logger.error(f"❌ 获取权重失败：{e}")
            return None
    
    async def get_low_weight_memories(self, threshold: float = 0.3) -> List[Dict[str, Any]]:
        """获取低权重记忆"""
        try:
            cursor = self.weights_collection.find({"current_weight": {"$lt": threshold}})
            return await cursor.to_list(length=100)
        except Exception as e:
            logger.error(f"❌ 获取低权重记忆失败：{e}")
            return []
    
    # ====== 遗忘曲线存储 ==========
    
    async def save_forgetting(self, forgetting_doc: ForgettingDocument) -> bool:
        """保存遗忘曲线信息"""
        try:
            await self.forgetting_collection.update_one(
                {"memory_id": forgetting_doc.memory_id},
                {"$set": forgetting_doc.to_dict()},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"❌ 保存遗忘曲线失败：{e}")
            return False
    
    async def get_forgetting(self, memory_id: str) -> Optional[ForgettingDocument]:
        """获取遗忘曲线信息"""
        try:
            doc = await self.forgetting_collection.find_one({"memory_id": memory_id})
            if doc:
                return ForgettingDocument(
                    memory_id=doc["memory_id"],
                    initial_weight=doc["initial_weight"],
                    current_weight=doc["current_weight"],
                    days_since_creation=doc["days_since_creation"],
                    days_since_review=doc["days_since_review"],
                    next_review_date=doc["next_review_date"],
                    time_constant=doc["time_constant"],
                    estimated_retention=doc["estimated_retention"],
                    recommended_action=doc["recommended_action"],
                    reviewed_at=doc["reviewed_at"],
                    created_at=datetime.fromisoformat(doc["created_at"]),
                )
            return None
        except Exception as e:
            logger.error(f"❌ 获取遗忘曲线失败：{e}")
            return None
    
    async def get_pending_reviews(self) -> List[Dict[str, Any]]:
        """获取待复习记忆"""
        try:
            now = datetime.now()
            cursor = self.forgetting_collection.find({
                "$or": [
                    {"next_review_date": {"$lte": now.isoformat()}},
                    {"next_review_date": {"$exists": False}},
                ]
            })
            return await cursor.to_list(length=100)
        except Exception as e:
            logger.error(f"❌ 获取待复习失败：{e}")
            return []
    
    # ====== 冲突存储 ==========
    
    async def save_conflict(self, conflict_doc: ConflictDocument) -> bool:
        """保存冲突信息"""
        try:
            await self.conflicts_collection.update_one(
                {"conflict_id": conflict_doc.conflict_id},
                {"$set": conflict_doc.to_dict()},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"❌ 保存冲突失败：{e}")
            return False
    
    async def get_conflicts(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取冲突列表"""
        try:
            filter_query = {}
            if status:
                filter_query["status"] = status
            
            cursor = self.conflicts_collection.find(filter_query).sort("created_at", -1)
            return await cursor.to_list(length=100)
        except Exception as e:
            logger.error(f"❌ 获取冲突失败：{e}")
            return []
    
    async def delete_conflict(self, conflict_id: str) -> bool:
        """删除冲突记录"""
        try:
            result = await self.conflicts_collection.delete_one({"conflict_id": conflict_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"❌ 删除冲突失败：{e}")
            return False
    
    # ====== 释放历史存储 ==========
    
    async def save_release(self, release_doc: ReleaseDocument) -> bool:
        """保存释放历史"""
        try:
            await self.releases_collection.insert_one(release_doc.to_dict())
            return True
        except Exception as e:
            logger.error(f"❌ 保存释放历史失败：{e}")
            return False
    
    async def get_release_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取释放历史"""
        try:
            cursor = self.releases_collection.find().limit(limit).sort("executed_at", -1)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"❌ 获取释放历史失败：{e}")
            return []
    
    # ====== 与 EverMemOS 记忆层集成 ==========
    
    async def sync_memories_from_memcell(
        self,
        memcell_id: str,
        memories: List[Dict[str, Any]]
    ) -> int:
        """
        从 MemCell 同步记忆到数据库
        
        Args:
            memcell_id: MemCell ID
            memories: 记忆列表
            
        Returns:
            int: 同步的记忆数量
        """
        synced = 0
        now = datetime.now()
        
        for memory in memories:
            memory_id = memory.get("id") or memory.get("memory_id")
            
            # 1. 保存权重
            weight_doc = WeightDocument(
                memory_id=memory_id,
                current_weight=memory.get("weight", 0.5),
                initial_weight=memory.get("weight", 0.5),
                weight_level=memory.get("weight_level", "MEDIUM"),
                component_scores=memory.get("component_scores", {}),
                last_calculated=now,
            )
            await self.save_weight(weight_doc)
            synced += 1
            
            # 2. 保存遗忘曲线
            created_at = memory.get("created_at") or now
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)
            
            forgetting_doc = ForgettingDocument(
                memory_id=memory_id,
                initial_weight=memory.get("weight", 0.5),
                current_weight=memory.get("weight", 0.5),
                days_since_creation=(now - created_at).days,
                days_since_review=None,
                next_review_date=(created_at + timedelta(days=7)).isoformat(),
                time_constant=14,
                estimated_retention=1.0,
                recommended_action="KEEP",
                reviewed_at=None,
                created_at=created_at,
            )
            await self.save_forgetting(forgetting_doc)
        
        logger.info(f"✅ 从 MemCell 同步 {synced} 条记忆")
        return synced
    
    async def get_memories_for_review(self, limit: int = 100) -> List[Dict[str, Any]]:
        """获取需要 Review 梦境处理的记忆"""
        try:
            # 获取最近创建或访问的记忆
            cursor = self.weights_collection.find({}).sort("last_calculated", -1).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"❌ 获取待处理记忆失败：{e}")
            return []
    
    async def get_memories_for_integration(self, limit: int = 100) -> List[Dict[str, Any]]:
        """获取需要 Integration 梦境处理的记忆"""
        try:
            # 获取低权重记忆
            cursor = self.weights_collection.find({"current_weight": {"$lt": 0.5}}).sort("current_weight", 1).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"❌ 获取待整合记忆失败：{e}")
            return []
    
    async def get_memories_for_association(self, limit: int = 100) -> List[Dict[str, Any]]:
        """获取需要 Association 梦境处理的记忆"""
        try:
            # 获取中等权重的记忆，可能有关联潜力
            cursor = self.weights_collection.find({
                "current_weight": {"$gte": 0.3, "$lte": 0.7}
            }).sort("current_weight", 1).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"❌ 获取待关联记忆失败：{e}")
            return []


# ============ 工厂函数 ============

def get_mongodb_integration() -> DreamEngineMongoDBIntegration:
    """获取 MongoDB 集成实例"""
    from core.di.utils import get_bean_by_type
    return get_bean_by_type(DreamEngineMongoDBIntegration)


# ============ 工具函数 ============

async def init_mongodb_integration(uri: str = "mongodb://localhost:27017", 
                                   db_name: str = "evermemos_dream") -> DreamEngineMongoDBIntegration:
    """
    初始化 MongoDB 集成
    
    Args:
        uri: MongoDB URI
        db_name: 数据库名称
        
    Returns:
        DreamEngineMongoDBIntegration: 集成实例
    """
    integration = DreamEngineMongoDBIntegration(uri, db_name)
    await integration.connect()
    return integration
