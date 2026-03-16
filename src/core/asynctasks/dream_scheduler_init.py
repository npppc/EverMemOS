#!/usr/bin/env python3
"""
Dream system initialization

Initialize and start the dream scheduler
"""

import asyncio
import logging
from core.di.utils import get_bean_by_type
from core.observation.logger import get_logger

logger = get_logger(__name__)

# Global reference to dream scheduler to keep it alive
_dream_scheduler_ref = None


def init_dream_scheduler():
    """
    Initialize and start the dream scheduler
    
    Returns:
        DreamScheduler: The initialized dream scheduler
    """
    global _dream_scheduler_ref
    
    if _dream_scheduler_ref is not None:
        logger.warning("Dream scheduler already initialized")
        return _dream_scheduler_ref
    
    logger.info("🌙 Initializing dream scheduler...")
    
    try:
        # Get dream engine and scheduler components
        dream_engine = get_bean_by_type("dream_engine")
        dream_scheduler = get_bean_by_type("dream_scheduler")
        
        # Start the scheduler
        asyncio.run(dream_scheduler.start())
        
        _dream_scheduler_ref = dream_scheduler
        
        logger.info("✅ Dream scheduler initialized and started")
        return dream_scheduler
        
    except Exception as e:
        logger.error("❌ Dream scheduler initialization failed: %s", e)
        raise


def get_dream_scheduler():
    """
    Get the initialized dream scheduler
    
    Returns:
        DreamScheduler: The dream scheduler instance
    """
    if _dream_scheduler_ref is None:
        return init_dream_scheduler()
    return _dream_scheduler_ref


if __name__ == "__main__":
    # Test initialization
    scheduler = init_dream_scheduler()
    logger.info("Dream scheduler: %s", scheduler)
