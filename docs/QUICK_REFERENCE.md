# 梦境引擎 - 快速参考卡

## 🚀 快速开始（3 步完成）

### 1. 安装
```bash
cd /path/to/openclaw_plugins/
cp -r dream_engine .
```

### 2. 配置
```yaml
plugins:
  dream_engine:
    enabled: true
    storage: mongodb  # 或 memory
```

### 3. 启用
```bash
openclaw plugin enable dream_engine
```

---

## ⚡ 核心功能速览

| 功能 | 说明 | 触发时机 |
|------|------|------|
| **Review** | 回顾型，巩固记忆 | 60 分钟/次 |
| **Integration** | 整合型，消除冗余 | 240 分钟/次 |
| **Association** | 联想型，发现关联 | 24 小时/次 |

---

## 📅 触发机制

### 自动触发（默认）
```
时间：03:00-06:00
条件：用户空闲
自动：是
```

### 手动触发
```bash
# OpenClaw 命令
openclaw plugin trigger dream_engine.review
openclaw plugin trigger dream_engine.integration
openclaw plugin trigger dream_engine.association

# 或 Python API
from openclaw.core import get_plugin
plugin = get_plugin("dream_engine")
plugin.on_dream_request("review")
```

---

## 💾 数据存储

### 选择存储后端

| 后端 | 配置 | 用途 |
|------|------|--|
| **memory** | `storage: memory` | 开发测试 |
| **mongodb** | `storage: mongodb` | 生产环境 |
| **md_file** | `storage: md_file` | 未来支持 |

### MongoDB 配置
```yaml
plugins:
  dream_engine:
    storage: mongodb
    mongodb_uri: "mongodb://localhost:27017"
    database_name: "dream_engine"
```

### .md 文件存储（未来支持）
```yaml
plugins:
  dream_engine:
    storage: md_file
    md_dir: "./.openclaw/memory"
```

---

## 🎯 作用效果

### 对会话的影响

**1. 偏好记忆**
```
原始："我喜欢咖啡"
梦境后：权重提升 → 下次优先推荐咖啡
```

**2. 技能记忆**
```
原始："我熟悉 Python"
梦境后：记忆固化 → 推荐高级内容，避免基础解释
```

**3. 跨领域关联**
```
原始："学习深度学习" + "喜欢咖啡"
梦境后：生成见解 → 建议休息
```

---

## 🔧 常用命令

### 查看状态
```bash
openclaw plugin status dream_engine
```

### 查看日志
```bash
openclaw plugin logs dream_engine --tail 100
```

### 启动/停止
```bash
openclaw plugin start dream_engine
openclaw plugin stop dream_engine
```

### 重启
```bash
openclaw plugin restart dream_engine
```

---

## 📖 配置文件参考

### 完整配置
```yaml
plugins:
  dream_engine:
    enabled: true              # 是否启用
    storage: memory           # 存储后端
    
    # MongoDB 配置
    mongodb_uri: "mongodb://localhost:27017"
    database_name: "dream_engine"
    
    # 执行间隔
    dream_interval: 60
    
    # 执行时间窗口
    execution_window:
      start: "03:00"
      end: "06:00"
```

### 最小配置
```yaml
plugins:
  dream_engine:
    enabled: true
    storage: memory
```

---

## 🐛 故障排查

### 问题 1: 插件未启动
```bash
# 检查状态
openclaw plugin status dream_engine

# 查看日志
openclaw plugin logs dream_engine
```

### 问题 2: MongoDB 连接失败
```bash
# 检查 MongoDB 是否运行
brew services list | grep mongodb

# 重启 MongoDB
brew services restart mongodb-community
```

### 问题 3: 不触发梦境
```bash
# 检查时间窗口
openclaw plugin status dream_engine

# 手动触发测试
openclaw plugin trigger dream_engine.review
```

---

## 💡 最佳实践

### ✅ 推荐
- 生产环境使用 MongoDB 存储
- 在用户空闲时段运行
- 定期查看日志
- 监控记忆数量

### ❌ 避免
- 生产环境使用内存存储
- 频繁手动触发
- 阻塞用户操作
- 忽略错误日志

---

## 📞 支持

**文档**: [完整接入指南](ADVANCED 接入指南.md)  
**示例**: `src/openclaw_plugins/dream_engine/README.md`  
**配置**: `src/openclaw_plugins/dream_engine/CONFIGURATION.md`

---

**版本**: 1.0.0  
**更新日期**: 2026-03-16  
**状态**: ✅ 生产就绪
