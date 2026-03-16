#!/usr/bin/env python3
"""
Dreaming tasks initialization

Register the dreaming task scanning path during application startup
"""

from core.di.utils import get_bean_by_type
from core.asynctasks.task_scan_registry import TaskScanDirectoriesRegistry
from common_utils.project_path import src_dir
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def init_dreaming_tasks():
    """
    Initialize dreaming tasks
    
    Register the dreaming task scanning path to the task manager
    """
    logger.info("🌙 Initializing dreaming tasks...")
    
    try:
        # Get task manager
        task_manager = get_bean_by_type("task_manager")
        
        # Get the path to the dreaming tasks module
        dreaming_tasks_path = Path(src_dir) / "core" / "asynctasks"
        
        # Add to scan directories
        task_directories_registry = TaskScanDirectoriesRegistry()
        task_directories_registry.add_scan_path(str(dreaming_tasks_path))
        
        # Register tasks
        task_manager.scan_and_register_tasks(task_directories_registry)
        
        logger.info("✅ Dreaming tasks initialization completed")
        
    except Exception as e:
        logger.error("❌ Dreaming tasks initialization failed: %s", e)
        raise


if __name__ == "__main__":
    init_dreaming_tasks()
