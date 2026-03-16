"""
EverMemOS 统一配置
"""
from dataclasses import dataclass
from typing import List

@dataclass
class MemoryDigestConfig:
    """消化引擎配置"""
    enabled: bool = True
    compression_threshold: int = 50
    max_summary_length: int = 500
    digest_interval_minutes: int = 30
    min_memory_weight_for_summary: float = 0.5
    knowledge_depth: int = 3

@dataclass
class DreamingConfig:
    """梦境引擎配置"""
    enabled: bool = True
    review_interval_minutes: int = 60
    integration_interval_minutes: int = 120
    association_interval_minutes: int = 180
    mongodb_enabled: bool = True

@dataclass
class MemoryWeightConfig:
    """权重计算配置"""
    enabled: bool = True
    base_weight: float = 0.8
    interaction_factor: float = 0.1
    recency_factor: float = 0.1

@dataclass
class ForgettingCurveConfig:
    """遗忘曲线配置"""
    enabled: bool = True
    curve_type: str = "ebbinghaus"
    review_threshold: float = 0.3
    review_interval_hours: int = 24

@dataclass
class ErrorCorrectionConfig:
    """错误修正配置"""
    enabled: bool = True
    detection_threshold: float = 0.8
    auto_fix: bool = True

@dataclass
class MemoryReleaseConfig:
    """记忆释放配置"""
    enabled: bool = True
    max_storage_mb: int = 500
    release_threshold: float = 0.2
    clean_old_reviews: bool = True

class Config:
    """主配置类"""
    memory_digest = MemoryDigestConfig()
    dreaming = DreamingConfig()
    memory_weight = MemoryWeightConfig()
    forgetting_curve = ForgettingCurveConfig()
    error_correction = ErrorCorrectionConfig()
    memory_release = MemoryReleaseConfig()

# 默认配置实例
DEFAULT_CONFIG = Config()
