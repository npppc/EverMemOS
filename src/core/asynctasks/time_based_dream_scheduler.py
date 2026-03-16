#!/usr/bin/env python3
"""
Time-based Dream Scheduler - Enhanced with conflict prevention

This scheduler implements time-based execution windows to avoid conflicts
with OpenClaw LCM session compression.
"""

import asyncio
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from zoneinfo import ZoneInfo
import os
from core.di.decorators import component
from core.observation.logger import get_logger
from core.asynctasks.dreaming_tasks import (
    DreamEngine,
    DreamScheduler as BaseDreamScheduler,
    DreamType,
    DreamContext,
    DreamStats,
)

logger = get_logger(__name__)


@dataclass
class TimeWindow:
    """时间窗口配置"""
    start: str  # "HH:MM"
    end: str
    timezone: str = "Asia/Shanghai"


@dataclass
class DreamTaskConfig:
    """梦境任务配置"""
    enabled: bool = True
    interval_minutes: int = 60
    execution_window: TimeWindow = field(default_factory=TimeWindow)
    priority: int = 1  # 1=highest, 3=lowest


class TimeBasedDreamScheduler(BaseDreamScheduler):
    """
    基于时间窗口的梦境调度器
    
    职责：
    1. 在指定时间窗口内执行任务
    2. 避免与 OpenClaw LCM 压缩冲突
    3. 错峰执行，保证系统资源
    """
    
    def __init__(
        self,
        dream_engine: DreamEngine,
        config: Optional[Dict[str, Any]] = None
    ):
        super().__init__(dream_engine)
        
        # 默认配置
        self.default_config: Dict[str, DreamTaskConfig] = {
            DreamType.REVIEW.value: DreamTaskConfig(
                enabled=True,
                interval_minutes=60,
                execution_window=TimeWindow(
                    start="03:00",
                    end="06:00",
                    timezone="Asia/Shanghai"
                ),
                priority=1
            ),
            DreamType.INTEGRATION.value: DreamTaskConfig(
                enabled=True,
                interval_minutes=240,
                execution_window=TimeWindow(
                    start="03:00",
                    end="06:00",
                    timezone="Asia/Shanghai"
                ),
                priority=2
            ),
            DreamType.ASSOCIATION.value: DreamTaskConfig(
                enabled=True,
                interval_minutes=1440,
                execution_window=TimeWindow(
                    start="04:00",
                    end="05:00",
                    timezone="Asia/Shanghai"
                ),
                priority=3
            ),
        }
        
        # 用户活跃时段配置（默认 7:00-22:00）
        self.user_activity_hours = {
            "start": "07:00",
            "end": "22:00",
            "timezone": "Asia/Shanghai"
        }
        
        # 与 LCM 压缩的错峰时间（分钟）
        self.lcm_compression_stagger_minutes = 30
        
        # 当前配置
        self.config: Dict[str, DreamTaskConfig] = self.default_config.copy()
        
        # 上次执行时间
        self.last_execution: Dict[str, datetime] = {}
        
        # 系统状态
        self.system_load = 0  # 0-100
        self.lcm_compression_in_progress = False
        
        logger.info("🧠 基于时间窗口的梦境调度器初始化完成")
    
    def load_config(self, config: Dict[str, Any]) -> None:
        """加载配置"""
        if not config:
            return
        
        # 加载用户活动时段
        if "user_activity_hours" in config:
            self.user_activity_hours = config["user_activity_hours"]
        
        # 加载 LCM 错峰配置
        if "lc_compression_stagger_minutes" in config:
            self.lcm_compression_stagger_minutes = config["lc_compression_stagger_minutes"]
        
        # 加载各梦境类型配置
        for dream_type, type_config in config.get("dream_scheduler", {}).items():
            if dream_type in self.config:
                self.config[dream_type].enabled = type_config.get("enabled", True)
                self.config[dream_type].interval_minutes = type_config.get("interval_minutes", 60)
                if "execution_window" in type_config:
                    window = type_config["execution_window"]
                    self.config[dream_type].execution_window = TimeWindow(
                        start=window.get("start", "03:00"),
                        end=window.get("end", "06:00"),
                        timezone=window.get("timezone", "Asia/Shanghai")
                    )
        
        logger.info("📋 已加载梦境调度器配置")
    
    def is_in_execution_window(self, dream_type: str) -> bool:
        """检查是否在执行窗口内"""
        config = self.config.get(dream_type)
        if not config:
            return False
        
        if not config.enabled:
            return False
        
        # 获取当前时间
        tz = ZoneInfo(config.execution_window.timezone)
        now = datetime.now(tz)
        current_time = now.strftime("%H:%M")
        
        # 检查是否在用户活动时段
        if self._is_in_user_activity_hours():
            logger.debug(f"⏰ 当前在用户活动时段 ({self.user_activity_hours['start']}-{self.user_activity_hours['end']})，跳过执行")
            return False
        
        # 检查 LCM 压缩冲突
        if self.lcm_compression_in_progress:
            logger.debug(f"⚠️ LCM 压缩进行中，跳过执行")
            return False
        
        # 检查时间窗口
        start_time = config.execution_window.start
        end_time = config.execution_window.end
        
        if start_time <= current_time <= end_time:
            return True
        
        return False
    
    def _is_in_user_activity_hours(self) -> bool:
        """检查当前是否在用户活动时段"""
        tz = ZoneInfo(self.user_activity_hours["timezone"])
        now = datetime.now(tz)
        current_time = now.strftime("%H:%M")
        
        start_time = self.user_activity_hours["start"]
        end_time = self.user_activity_hours["end"]
        
        return start_time <= current_time <= end_time
    
    def should_execute(self, dream_type: str) -> bool:
        """判断是否应该执行任务"""
        # 检查时间窗口
        if not self.is_in_execution_window(dream_type):
            return False
        
        # 检查执行间隔
        config = self.config.get(dream_type)
        if not config:
            return False
        
        last_time = self.last_execution.get(dream_type)
        if last_time:
            minutes_since_last = (datetime.now() - last_time).total_seconds() / 60
            if minutes_since_last < config.interval_minutes:
                return False
        
        # 检查并发限制
        concurrent_count = sum(
            1 for ctx in self.dream_engine.active_dreams.values()
            if ctx.dream_type.value == dream_type
        )
        if concurrent_count >= self.dream_engine.config.get("max_concurrent_dreams", 1):
            return False
        
        return True
    
    async def _scheduler_loop(self) -> None:
        """调度器主循环（增强版）"""
        while self.is_running:
            try:
                # 检查每种梦境类型
                for dream_type in [dt.value for dt in DreamType]:
                    if not self.should_execute(dream_type):
                        continue
                    
                    logger.info(f"🌙 触发梦境任务：{dream_type.value} (时间窗口内)")
                    await self.dream_engine.start_dream(dream_type.value)
                    
                    # 记录执行时间
                    self.last_execution[dream_type] = datetime.now()
                
                # 检查间隔：10 秒
                await asyncio.sleep(10)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"⚠️ 调度器错误：{str(e)}")
                await asyncio.sleep(30)
    
    def update_config(
        self,
        dream_type: str,
        interval_minutes: Optional[int] = None,
        enabled: Optional[bool] = None,
        execution_window: Optional[Dict[str, str]] = None
    ) -> None:
        """
        更新梦境配置
        
        Args:
            dream_type: 梦境类型
            interval_minutes: 新的执行间隔（分钟）
            enabled: 是否启用
            execution_window: 执行窗口配置 {"start": "HH:MM", "end": "HH:MM"}
        """
        try:
            dt = dream_type.lower()
            if dt not in self.config:
                logger.warning(f"未知的梦境类型：{dream_type}")
                return
            
            if interval_minutes is not None:
                self.config[dt].interval_minutes = interval_minutes
            
            if enabled is not None:
                self.config[dt].enabled = enabled
            
            if execution_window:
                tz = self.config[dt].execution_window.timezone
                self.config[dt].execution_window = TimeWindow(
                    start=execution_window.get("start", "03:00"),
                    end=execution_window.get("end", "06:00"),
                    timezone=tz
                )
            
            logger.info(f"🌙 更新梦境配置：{dream_type}")
        except Exception as e:
            logger.error(f"⚠️ 更新梦境配置失败：{e}")
    
    def set_lcm_compression_status(self, in_progress: bool) -> None:
        """设置 LCM 压缩状态"""
        self.lcm_compression_in_progress = in_progress
        logger.info(f"🔧 LCM 压缩状态更新：{in_progress}")
    
    def get_detailed_status(self) -> Dict[str, Any]:
        """获取详细状态"""
        tz = ZoneInfo("Asia/Shanghai")
        now = datetime.now(tz).strftime("%H:%M")
        
        status = {
            "is_running": self.is_running,
            "current_time": now,
            "config": {
                dt: {
                    "enabled": cfg.enabled,
                    "interval_minutes": cfg.interval_minutes,
                    "execution_window": {
                        "start": cfg.execution_window.start,
                        "end": cfg.execution_window.end
                    },
                    "last_execution": self.last_execution.get(dt)
                }
                for dt, cfg in self.config.items()
            },
            "system_state": {
                "lcm_compression_active": self.lcm_compression_in_progress,
                "user_activity_hours": f"{self.user_activity_hours['start']}-{self.user_activity_hours['end']}",
                "active_dreams": len(self.dream_engine.active_dreams)
            }
        }
        
        return status


# Factory function
def create_time_based_dream_scheduler(
    dream_engine: DreamEngine,
    config: Optional[Dict[str, Any]] = None
) -> TimeBasedDreamScheduler:
    """创建基于时间窗口的梦境调度器"""
    scheduler = TimeBasedDreamScheduler(dream_engine, config)
    scheduler.load_config(config)
    return scheduler
