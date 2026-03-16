#!/usr/bin/env python3
"""
Conflict Detection Module

Detects and prevents conflicts between EverMemOS Dream Scheduler
and OpenClaw LCM compression.
"""

import asyncio
from datetime import datetime
from typing import Dict, Any, Optional
from zoneinfo import ZoneInfo
from core.di.decorators import component
from core.observation.logger import get_logger

logger = get_logger(__name__)


class ConflictDetector:
    """冲突检测器"""
    
    def __init__(self):
        self.lcm_compression_state = {
            "in_progress": False,
            "last_start_time": None,
            "last_end_time": None,
            "status_log": []
        }
        
        self.dream_scheduler_state = {
            "active_dreams": 0,
            "current_dream_type": None,
            "last_execution": None
        }
        
        self.conflict_log = []
        
        logger.info("🔍 冲突检测器初始化完成")
    
    def set_lcm_compression_status(self, in_progress: bool, duration_seconds: Optional[int] = None) -> None:
        """设置 LCM 压缩状态"""
        self.lcm_compression_state["in_progress"] = in_progress
        tz = ZoneInfo("Asia/Shanghai")
        now = datetime.now(tz).strftime("%H:%M")
        
        if in_progress:
            self.lcm_compression_state["last_start_time"] = now
            logger.warning(f"🔧 LCM 压缩开始 at {now}")
            self._log_conflict("lcm_started", now)
        else:
            self.lcm_compression_state["last_end_time"] = now
            logger.info(f"✅ LCM 压缩结束 at {now}")
            self._log_conflict("lcm_finished", now)
    
    def set_dream_scheduler_status(
        self,
        active_dreams: int,
        current_dream_type: Optional[str] = None
    ) -> None:
        """设置梦境调度器状态"""
        self.dream_scheduler_state["active_dreams"] = active_dreams
        self.dream_scheduler_state["current_dream_type"] = current_dream_type
        
        if active_dreams > 0 and current_dream_type:
            tz = ZoneInfo("Asia/Shanghai")
            now = datetime.now(tz).strftime("%H:%M")
            logger.info(f"🌙 梦境进行中：{current_dream_type}, {active_dreams} 个")
            self._log_conflict("dream_started", now, current_dream_type)
    
    def detect_conflict(self) -> Dict[str, Any]:
        """检测当前冲突状态"""
        conflict = {
            "has_conflict": False,
            "conflict_type": None,
            "lcm_status": self.lcm_compression_state["in_progress"],
            "dream_status": self.dream_scheduler_state["active_dreams"] > 0,
            "timestamp": datetime.now().isoformat()
        }
        
        # 检查同时运行的情况
        if self.lcm_compression_state["in_progress"] and self.dream_scheduler_state["active_dreams"] > 0:
            conflict["has_conflict"] = True
            conflict["conflict_type"] = "both_active"
            logger.error(f"⚠️🔴 检测到冲突：LCM 压缩与梦境同时运行")
            self._log_conflict("conflict_detected", datetime.now().isoformat())
        
        return conflict
    
    def should_block_dream_execution(self) -> bool:
        """是否应该阻塞梦境执行"""
        # LCM 压缩中时阻塞梦境
        if self.lcm_compression_state["in_progress"]:
            return True
        
        # 如果已经有 2 个以上梦境同时运行
        if self.dream_scheduler_state["active_dreams"] >= 2:
            return True
        
        return False
    
    def should_block_lcm_compression(self) -> bool:
        """是否应该阻塞 LCM 压缩"""
        # 梦境引擎有活跃任务时，检查是否处于用户活动时段
        if self.dream_scheduler_state["active_dreams"] > 0:
            tz = ZoneInfo("Asia/Shanghai")
            now = datetime.now(tz)
            hour = now.hour
            minute = now.minute
            current_minutes = hour * 60 + minute
            
            # 用户活动时段 7:00-22:00
            if 7 * 60 <= current_minutes <= 22 * 60:
                return True
        
        return False
    
    def _log_conflict(self, event_type: str, timestamp: str, extra_data: Optional[str] = None) -> None:
        """记录冲突事件"""
        entry = {
            "event": event_type,
            "timestamp": timestamp,
            "lcm_active": self.lcm_compression_state["in_progress"],
            "dreams_active": self.dream_scheduler_state["active_dreams"]
        }
        if extra_data:
            entry["extra"] = extra_data
        
        self.conflict_log.append(entry)
        
        # 保持日志长度
        if len(self.conflict_log) > 100:
            self.conflict_log = self.conflict_log[-100:]
    
    def get_conflict_report(self) -> Dict[str, Any]:
        """生成冲突报告"""
        return {
            "current_state": {
                "lcm_compression_active": self.lcm_compression_state["in_progress"],
                "dream_scheduler_active": self.dream_scheduler_state["active_dreams"] > 0,
                "active_dreams_count": self.dream_scheduler_state["active_dreams"],
                "current_dream_type": self.dream_scheduler_state["current_dream_type"]
            },
            "conflict_history": self.conflict_log[-20:],
            "lcm_history": self.lcm_compression_state["status_log"][-10:]
        }
    
    def clear_log(self) -> None:
        """清除日志"""
        self.conflict_log = []
        logger.info("🧹 冲突日志已清除")


@component
def get_conflict_detector() -> ConflictDetector:
    """获取冲突检测器实例"""
    from core.di.utils import get_bean_by_type
    return get_bean_by_type(ConflictDetector)


def main():
    """测试函数"""
    detector = ConflictDetector()
    
    # 模拟 LCM 压缩
    detector.set_lcm_compression_status(True)
    
    # 模拟梦境执行
    detector.set_dream_scheduler_status(1, "review")
    
    # 检查冲突
    conflict = detector.detect_conflict()
    print(f"冲突状态：{conflict}")
    
    # 生成报告
    report = detector.get_conflict_report()
    print(f"冲突报告：{report}")


if __name__ == "__main__":
    main()
