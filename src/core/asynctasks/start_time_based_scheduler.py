#!/usr/bin/env python3
"""
启动基于时间窗口的梦境调度器

This script replaces the base DreamScheduler with TimeBasedDreamScheduler
and configures conflict prevention.
"""

import asyncio
import os
from pathlib import Path
from core.di import get_bean_by_type, DependencyContainer
from core.observation.logger import get_logger
from core.asynctasks.time_based_dream_scheduler import (
    TimeBasedDreamScheduler,
    create_time_based_dream_scheduler,
)
from core.asynctasks.dreaming_tasks import DreamEngine, get_dream_engine
from core.asynctasks.conflict_detector import get_conflict_detector

logger = get_logger(__name__)


async def main() -> None:
    """启动基于时间窗口的调度器"""
    logger.info("🚀 启动基于时间窗口的梦境调度器")
    
    try:
        # 获取依赖
        dream_engine = get_dream_engine()
        conflict_detector = get_conflict_detector()
        
        # 加载配置
        config_path = Path(os.environ.get(
            "DREAM_SCHEDULER_CONFIG_FILE",
            "config/dream-scheduler-time-based.json"
        ))
        config_path = Path(__file__).parent.parent.parent / config_path
        
        if config_path.exists():
            import json
            with open(config_path) as f:
                config = json.load(f)
            logger.info(f"📋 加载配置：{config_path}")
        else:
            config = None
            logger.warning(f"⚠️ 配置文件不存在：{config_path}，使用默认配置")
        
        # 创建基于时间窗口的调度器
        scheduler = create_time_based_dream_scheduler(dream_engine, config)
        
        # 注册为依赖
        container = DependencyContainer()
        container.register_instance("dream_scheduler", scheduler)
        
        logger.info("✅ 调度器注册完成")
        
        # 启动调度器
        await scheduler.start()
        logger.info("🌙 梦境调度器已启动")
        
        # 模拟运行
        while True:
            await asyncio.sleep(60)
            
            # 定期检查冲突
            if scheduler.is_running:
                conflict = conflict_detector.detect_conflict()
                if conflict["has_conflict"]:
                    logger.error(f"⚠️ 检测到冲突：{conflict}")
                
                status = scheduler.get_detailed_status()
                logger.debug(f"调度器状态：{status}")
                
        
    except Exception as e:
        logger.error(f"❌ 启动失败：{e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
