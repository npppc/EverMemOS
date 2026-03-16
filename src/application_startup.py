"""
Application startup module

Responsible for various initialization operations when the application starts
"""

# Import dependency injection related modules
from core.observation.logger import get_logger
from core.addons.addons_registry import ADDONS_REGISTRY
from core.addons.addonize.di_setup import (
    setup_dependency_injection,
    print_registered_beans,
)

# Recommended usage: get logger once at the top of the module, then use directly (high performance)
logger = get_logger(__name__)


def setup_all(load_entrypoints: bool = True):
    """
    Set up all components

    Args:
        load_entrypoints (bool): Whether to load addons from entry points. Default is True

    Returns:
        ComponentScanner: Configured component scanner
    """
    # 0. Load addons entry points (if enabled)
    if load_entrypoints:
        logger.info("🔌 Loading addons entry points...")
        ADDONS_REGISTRY.load_entrypoints()

    # Get all addons
    all_addons = ADDONS_REGISTRY.get_all()
    logger.info("📦 Loaded %d addons in total", len(all_addons))

    # 1. Set up dependency injection
    scanner = setup_dependency_injection(all_addons)

    # 2. Set up asynchronous tasks
    setup_async_tasks(all_addons)

    # 3. Initialize dreaming tasks
    from core.asynctasks.init_dreaming_tasks import init_dreaming_tasks
    init_dreaming_tasks()

    # 4. Start dream scheduler (async background)
    # Note: This is started in background, does not block startup
    from core.asynctasks.dream_scheduler_init import init_dream_scheduler
    try:
        init_dream_scheduler()
        logger.info("🌙 Dream scheduler started in background")
    except Exception as e:
        logger.warning("⚠️ Dream scheduler initialization skipped: %s", e)

    return scanner


if __name__ == "__main__":
    # Start dependency injection
    setup_all()

    # Print registered Bean information
    print_registered_beans()

    # Print registered tasks
    from core.addons.addonize.asynctasks_setup import print_registered_tasks

    print_registered_tasks()

    logger.info("\n✨ Application startup completed!")
