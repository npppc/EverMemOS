#!/bin/bash
# EverMemOS 合并完成 - Git 提交准备

set -e

echo ""
echo "============================================="
echo "EverMemOS 合并完成 - 提交准备"
echo "============================================="
echo ""

# 进入 EverMemOS 目录
cd /Users/npc/.openclaw/EverMemOS

echo "📋 检查变更..."
echo ""

# 1. 查看变更统计
echo "📊 变更统计:"
echo "-------------------"
git diff --stat
echo ""

# 2. 查看具体文件变更
echo "📝 受影响的文件:"
echo "-------------------"
git status --short
echo ""

# 3. 确认备份存在
echo "💾 备份检查:"
echo "-------------------"
if [ -d "/Users/npc/.openclaw/EverMemOS.backup" ]; then
    echo "✅ 备份存在：/Users/npc/.openclaw/EverMemOS.backup"
else
    echo "⚠️ 备份不存在！"
fi
echo ""

# 4. 确认核心文件存在
echo "📁 核心文件检查:"
echo "-------------------"
CORE_FILES=(
    "src/core/asynctasks/memory_digest_engine.py"
    "src/core/asynctasks/dreaming_tasks.py"
    "src/core/asynctasks/memory_weight_calculator.py"
    "src/core/asynctasks/forgetting_curve.py"
    "src/core/asynctasks/error_correction.py"
    "src/core/asynctasks/memory_release.py"
    "src/core/asynctasks/dreaming_tasks.py"
)

for file in "${CORE_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ $file (缺失)"
    fi
done
echo ""

# 5. 显示当前分支
echo "🌿 当前分支:"
echo "-------------------"
git branch
echo ""

# 6. 显示提交历史
echo "📜 最近 3 次提交:"
echo "-------------------"
git log --oneline -3
echo ""

echo "============================================="
echo "✅ 检查完成"
echo "============================================="
echo ""
echo "准备提交代码?"
echo ""
echo "1. 确认无误后执行：git add -A && git commit -m 'refactor: 统一记忆管理系统'
2. 推送远程：git push origin agent_memory"
echo ""
echo "如果需要回滚："
echo "rm -rf /Users/npc/.openclaw/EverMemOS"
echo "mv /Users/npc/.openclaw/EverMemOS.backup /Users/npc/.openclaw/EverMemOS"
echo "============================================="
