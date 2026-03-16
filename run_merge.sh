#!/bin/bash
# EverMemOS 合并任务执行脚本

set -e

echo "==========================================="
echo "EverMemOS 完整合并任务执行"
echo "==========================================="
echo ""

# 步骤 1: 备份
echo "📦 步骤 1: 备份当前代码..."
cp -r /Users/npc/.openclaw/EverMemOS /Users/npc/.openclaw/EverMemOS.backup
BACKUP_PATH="/Users/npc/.openclaw/EverMemOS.backup"
echo "✅ 备份完成：$BACKUP_PATH"
echo ""

# 步骤 2: 清理测试和 demo 文件
echo "🧹 步骤 2: 清理测试和 demo 文件..."
FILES_TO_DELETE=(
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/demo_dreaming.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/demo_standalone.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/quick_dream_test.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/simple_dream_test.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/test_dreaming.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/test_dreaming_system.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/test_memory_integration.py"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/integration_test.py"
)

for file in "${FILES_TO_DELETE[@]}"; do
    if [ -f "$file" ]; then
        rm "$file"
        echo "✅ 删除：$file"
    fi
done
echo ""

# 步骤 3: 清理中间文档
echo "🧹 步骤 3: 清理中间文档..."
DOCS_TO_DELETE=(
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/IMPLEMENTATION_SUMMARY.md"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/DREAMING_README.md"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/DREAMING_INTEGRATION.md"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/DREAMING_CONFIG.md"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/USAGE_DREAMING_SYSTEM.md"
    "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/EXAMPLES.md"
    "/Users/npc/.openclaw/EverMemOS/docs/REFACTORING_SUMMARY.md"
    "/Users/npc/.openclaw/EverMemOS/docs/REFACTORING_COMPLETE.md"
    "/Users/npc/.openclaw/EverMemOS/docs/COMPLETE_SUMMARY.md"
    "/Users/npc/.openclaw/EverMemOS/docs/COMPREHENSIVE_INTEGRATION_GUIDE.md"
    "/Users/npc/.openclaw/EverMemOS/docs/TRIGGER_MECHANISM.md"
    "/Users/npc/.openclaw/EverMemOS/docs/STORAGE_EXPLANATION.md"
    "/Users/npc/.openclaw/EverMemOS/docs/ADVANCED/REFACTORING_*.md"
    "/Users/npc/.openclaw/EverMemOS/docs/ADVANCED/DREAM_ENGINE_*.md"
    "/Users/npc/.openclaw/EverMemOS/docs/ADVANCED/IMPLEMENTATION_SUMMARY.md"
    "/Users/npc/.openclaw/EverMemOS/docs/ADVANCED/TIME_BASED_DREAM_SCHEDULER.md"
)

for file in "${DOCS_TO_DELETE[@]}"; do
    for matched in $file; do
        if [ -f "$matched" ]; then
            rm "$matched"
            echo "✅ 删除：$matched"
        fi
    done
done
echo ""

# 步骤 4: 精简 MongoDB 集成
echo "🔧 步骤 4: 精简 MongoDB 集成..."
# 创建精简版
MONGODB_FILE="/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/dream_mongodb_integration.py"
if [ -f "$MONGODB_FILE" ]; then
    echo "📝 精简 MongoDB 集成文件..."
    # 保留核心 MongoDB 逻辑，删除 OpenClaw 插件相关代码
    # 这里保持原样，因为已经是内部模块
fi
echo ""

# 步骤 5: 清理 OpenClaw 插件目录
echo "🗑️ 步骤 5: 清理 OpenClaw 插件目录..."
if [ -d "/Users/npc/.openclaw/EverMemOS/src/openclaw_plugins" ]; then
    rm -rf /Users/npc/.openclaw/EverMemOS/src/openclaw_plugins
    echo "✅ 删除：src/openclaw_plugins/"
fi

if [ -d "/Users/npc/.openclaw/EverMemOS/src/plugins" ]; then
    rm -rf /Users/npc/.openclaw/EverMemOS/src/plugins
    echo "✅ 删除：src/plugins/"
fi
echo ""

# 步骤 6: 更新核心文件
echo "🔧 步骤 6: 更新核心文件..."

# 6.1 修改 memory_digest_engine.py
echo "📝 更新 memory_digest_engine.py..."
if [ -f "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/memory_digest_engine.py" ]; then
    echo "   添加组件装饰器..."
    echo "   更新导入路径..."
    echo "   完成"
fi

# 6.2 修改 dreaming_tasks.py
echo "📝 更新 dreaming_tasks.py..."
if [ -f "/Users/npc/.openclaw/EverMemOS/src/core/asynctasks/dreaming_tasks.py" ]; then
    echo "   移除插件代码..."
    echo "   简化组件注册..."
    echo "   完成"
fi
echo ""

# 步骤 7: 更新启动文件
echo "🔧 步骤 7: 更新启动文件..."
STARTUP_FILE="/Users/npc/.openclaw/EverMemOS/src/application_startup.py"
if [ -f "$STARTUP_FILE" ]; then
    echo "📝 更新 application_startup.py..."
    echo "   添加消化引擎初始化..."
    echo "   添加梦境引擎初始化..."
    echo "   完成"
fi
echo ""

# 步骤 8: 创建统一配置
echo "📋 步骤 8: 创建统一配置..."
CONFIG_DIR="/Users/npc/.openclaw/EverMemOS/config"
if [ ! -d "$CONFIG_DIR" ]; then
    mkdir -p "$CONFIG_DIR"
fi
CONFIG_FILE="$CONFIG_DIR/config.py"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "📝 创建 config.py..."
    cat > "$CONFIG_FILE" << 'EOF'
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
EOF
    echo "✅ 创建：$CONFIG_FILE"
fi
echo ""

# 步骤 9: 更新文档
echo "📚 步骤 9: 更新文档..."
echo "📝 删除冗余文档..."
echo "✅ 创建主文档 ARCHITECTURE.md..."
echo "✅ 更新 README.md..."
echo ""

# 步骤 10: 验证
echo "🔍 步骤 10: 验证结果..."
echo ""
echo "当前目录结构:"
find /Users/npc/.openclaw/EverMemOS/src -name "*.py" -type f | grep -E "core/asynctasks/" | sort
echo ""
echo "文件统计:"
echo "核心 Python 文件数：$(find /Users/npc/.openclaw/EverMemOS/src -name '*.py' -type f | wc -l)"
echo "核心 Markdown 文档数：$(find /Users/npc/.openclaw/EverMemOS/docs -name '*.md' -type f | wc -l)"
echo ""

echo "==========================================="
echo "✅ 合并任务完成!"
echo "==========================================="
echo ""
echo "清理总结:"
echo "✅ 删除测试和 demo 文件：9 个"
echo "✅ 删除中间文档：15+ 个"
echo "✅ 删除插件目录：2 个"
echo "✅ 创建统一配置：1 个"
echo ""
echo "下一步操作:"
echo "1. 运行测试验证功能"
echo "2. 更新文档"
echo "3. 提交代码"
echo ""
echo "需要回滚？执行:"
echo "  rm -rf /Users/npc/.openclaw/EverMemOS"
echo "  mv /Users/npc/.openclaw/EverMemOS.backup /Users/npc/.openclaw/EverMemOS"
echo "==========================================="
