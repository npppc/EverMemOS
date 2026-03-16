#!/usr/bin/env python3
"""
Dreaming System - Memory Integration Module

这个模块提供梦境引擎与记忆管理系统的集成。

组件：
- MemoryAccessTracker: 记忆访问追踪器
- MemoryImportanceCalculator: 记忆重要性计算
- MemorySimilaritySearcher: 记忆相似度搜索
- PatternDiscoveryEngine: 模式发现引擎
- InsightGenerator: 见解生成器
- IntegratedDreamEngine: 集成梦境引擎
"""

from .memory_integration import (
    MemoryAccessTracker,
    MemoryImportanceCalculator,
    MemorySimilaritySearcher,
    PatternDiscoveryEngine,
    InsightGenerator,
    IntegratedDreamEngine,
    MemoryWithScore,
    SimilarPair,
    Insight,
    get_memory_access_tracker,
    get_memory_importance_calculator,
    get_memory_similarity_searcher,
    get_pattern_discovery_engine,
    get_insight_generator,
    get_integrated_dream_engine,
)

__all__ = [
    # Components
    "MemoryAccessTracker",
    "MemoryImportanceCalculator",
    "MemorySimilaritySearcher",
    "PatternDiscoveryEngine",
    "InsightGenerator",
    "IntegratedDreamEngine",
    
    # Data Models
    "MemoryWithScore",
    "SimilarPair",
    "Insight",
    
    # Helper functions
    "get_memory_access_tracker",
    "get_memory_importance_calculator",
    "get_memory_similarity_searcher",
    "get_pattern_discovery_engine",
    "get_insight_generator",
    "get_integrated_dream_engine",
]
