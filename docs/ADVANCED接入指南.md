# EverMemOS 梦境引擎 - OpenClaw 接入指南

## 📖 目录

1. [核心概念](#核心概念)
2. [接入 OpenClaw](#接入-openclaw)
3. [触发机制](#触发机制)
4. [作用效果](#作用效果)
5. [数据存储](#数据存储)
6. [实战示例](#实战示例)
7. [常见问题](#常见问题)

---

## 核心概念

### 什么是梦境引擎？

**梦境引擎** 是一个模拟人类大脑离线思考机制的后台处理系统。当用户不活跃时，它会自动执行三种梦境任务来处理记忆：

1. **Review 梦境（回顾型）**
   - 类似海马体回放
   - 分析最近的对话
   - 巩固重要记忆
   - 计算权重得分

2. **Integration 梦境（整合型）**
   - 类似突触稳态调节
   - 合并相似记忆
   - 消除冗余信息
   - 优化知识图谱

3. **Association 梦境（联想型）**
   - 类似默认模式网络
   - 发现跨领域关联
   - 生成新见解
   - 形成知识网络

---

## 接入 OpenClaw

### 方式一：作为 OpenClaw 插件（推荐）

#### 1. 安装插件

```bash
# 方式 A：克隆或复制插件到 OpenClaw 插件目录
cd /path/to/openclaw_plugins/
cp -r /Users/npc/.openclaw/EverMemOS/src/openclaw_plugins/dream_engine ./dream_engine

# 方式 B：使用 pip 安装（未来支持）
pip install dream_engine_plugin
```

#### 2. 配置插件

创建 `config.dream_engine.yml`:

```yaml
# 梦境引擎配置
plugins:
  dream_engine:
    # 是否启用
    enabled: true
    
    # 存储后端类型
    storage: memory  # 可选：memory, mongodb
    
    # MongoDB 配置（如果使用 mongodb）
    mongodb_uri: "mongodb://localhost:27017"
    database_name: "dream_engine"
    
    # 检查间隔（分钟）
    dream_interval: 60
    
    # 执行时间窗口（用户空闲时执行）
    execution_window:
      start: "03:00"
      end: "06:00"
```

#### 3. 启用插件

```bash
# 通过 OpenClaw 命令行
openclaw plugin enable dream_engine

# 或重启 OpenClaw 服务
openclaw restart
```

---

### 方式二：独立运行模式

```bash
# 运行独立演示
cd /Users/npc/.openclaw/EverMemOS/src
python3 core/asynctasks/demo_standalone.py
```

---

### 方式三：代码集成

```python
from core.asynctasks.dreaming_tasks import DreamEngine, DreamTaskManager
from plugins.memory_store_plugin import MemoryMemoryStore

# 创建梦境引擎
dream_engine = DreamEngine()
task_manager = DreamTaskManager(dream_engine, None)

# 手动触发梦境
dream_id = await task_manager.run_immediate_dream("review")
print(f"梦境 ID: {dream_id}")
```

---

## 触发机制

### 1. 自动触发（用户空闲时）

```
时间：03:00-06:00 (可配置)
触发条件：用户长时间不活跃
触发器：TimeBasedDreamScheduler
```

**工作流程**:
```mermaid
graph TD
    A[用户开始对话] --> B[记录到记忆系统]
    B --> C[用户继续活跃？]
    C -->|是 | B
    C -->|否 | D[等待空闲时段]
    D --> E[触发 Review 梦境]
    E --> F[巩固重要记忆]
    F --> G[240 分钟后触发 Integration]
    G --> H[24 小时后触发 Association]
```

**触发日志**:
```
[2026-03-16 12:30:00] [DreamEnginePlugin] 用户空闲，触发梦境任务
[2026-03-16 12:30:01] [DreamEnginePlugin] 触发 Review 梦境：dream_001
[2026-03-16 12:30:05] [DreamEngine] Review 梦境完成
```

### 2. 手动触发

```bash
# 通过 OpenClaw 命令行
openclaw plugin trigger dream_engine.review
openclaw plugin trigger dream_engine.integration
openclaw plugin trigger dream_engine.association
```

**Python API**:
```python
from openclaw.core import get_plugin

plugin = get_plugin("dream_engine")

# 手动触发 Review 梦境
review_id = plugin.on_dream_request("review")

# 手动触发 Integration 梦境
integration_id = plugin.on_dream_request("integration")

# 手动触发 Association 梦境
association_id = plugin.on_dream_request("association")
```

---

## 作用效果

### 对 OpenClaw 会话的影响

#### 1. 会话记忆增强

```python
# 原始会话
user: "我是一名软件工程师"
bot: "你好！很高兴认识你。"

# Review 梦境后 → 权重提升
记忆："用户是一名软件工程师"
权重：0.95 → 1.0 (重要)
```

#### 2. 相似对话合并

```python
# 第一次对话
user: "我想学习 Python"

# 第二次对话
user: "Python 怎么学"

# Integration 梦境后 → 合并为一条记忆
记忆："用户想学习 Python 编程"
权重：0.9
```

#### 3. 跨领域联想

```python
# 已有记忆
记忆 1: "用户喜欢咖啡"
记忆 2: "用户是软件工程师"

# Association 梦境后 → 生成新见解
新见解："用户可能喜欢在编程间隙喝咖啡"
置信度：0.75
```

### 实际效果演示

#### 场景 1: 用户偏好记忆

**对话记录**:
```
User: 我喜欢喝咖啡
User: 我不喜欢茶
User: 咖啡比茶好喝
```

**梦境引擎处理后**:
```json
{
  "id": "user_preference_001",
  "type": "episodic",
  "content": "用户喜欢喝咖啡，不喜欢茶",
  "weight": 0.95,
  "tags": ["偏好", "饮品"]
}
```

**会话影响**:
- 下次用户询问饮品时，优先推荐咖啡
- 系统记住用户偏好，提供更好的个性化体验

#### 场景 2: 技能记忆

**对话记录**:
```
User: 我熟悉 Python
User: 我使用过 Django
User: 我会写 SQL 查询
```

**梦境引擎处理后**:
```json
{
  "id": "user_skill_001",
  "type": "proficiency",
  "content": "用户熟悉 Python、Django 和 SQL",
  "weight": 0.9,
  "tags": ["技能", "编程"]
}
```

**会话影响**:
- 推荐适合的技术话题
- 提供更高水平的代码示例
- 避免解释基础概念

#### 场景 3: 知识关联

**对话记录**:
```
User: 我最近在学习深度学习
User: 我喜欢喝咖啡
```

**Association 梦境后**:
```json
{
  "type": "insight",
  "content": "用户在学习深度学习，可能需要在长时间学习中休息",
  "confidence": 0.8,
  "connections": ["深度学习", "咖啡"]
}
```

**会话影响**:
- 建议休息
- 提供学习资源
- 保持对话节奏

---

## 数据存储

### 存储后端选择

#### 1. 内存存储（开发测试）

**配置**:
```yaml
plugins:
  dream_engine:
    storage: memory
```

**特点**:
- ✅ 无需外部依赖
- ✅ 快速访问
- ❌ 重启后数据丢失
- ❌ 仅适合开发测试

**存储结构**:
```python
# 内存数据结构
memories = {
    "test_001": {
        "id": "test_001",
        "type": "episodic",
        "content": "内容...",
        "weight": 0.9,
        "tags": ["偏好", "饮品"],
        "created_at": "2026-03-16T12:00:00",
        "updated_at": "2026-03-16T12:00:00"
    }
}
```

---

#### 2. MongoDB 存储（生产环境）

**配置**:
```yaml
plugins:
  dream_engine:
    storage: mongodb
    mongodb_uri: "mongodb://localhost:27017"
    database_name: "dream_engine"
```

**特点**:
- ✅ 持久化存储
- ✅ 支持大量数据
- ✅ 支持向量搜索
- ✅ 适合生产环境

**数据库结构**:
```javascript
// MongoDB 数据库：dream_engine

// 集合 1: memories
{
  "_id": ObjectId("..."),
  "memory_id": "test_001",
  "type": "episodic",
  "content": "用户喜欢喝咖啡",
  "summary": "饮品偏好",
  "weight": 0.9,
  "status": "active",
  "tags": ["偏好", "饮品"],
  "metadata": {},
  "created_at": ISODate("2026-03-16T12:00:00Z"),
  "updated_at": ISODate("2026-03-16T12:00:00Z")
}

// 集合 2: weights
{
  "memory_id": "test_001",
  "weight": 0.9,
  "recency_score": 0.95,
  "frequency_score": 0.8,
  "feedback_score": 1.0,
  "sentiment_score": 0.9,
  "importance_score": 0.9
}

// 集合 3: embeddings (向量索引)
{
  "memory_id": "test_001",
  "embedding": [0.1, 0.2, 0.3, ...]  // 384 维向量
}
```

**安装和启动 MongoDB**:
```bash
# Mac 使用 Homebrew 安装
brew install mongodb-community

# 启动 MongoDB
brew services start mongodb-community

# 或手动启动
mongod --config /usr/local/etc/mongod.conf
```

---

### 3. .md 文件存储（未来支持）

**配置**:
```yaml
plugins:
  dream_engine:
    storage: md_file  # 未来支持
    md_dir: "./.openclaw/memory"
```

**存储结构**:
```markdown
# 记忆文件

## 记忆 ID: user_preference_001

- **类型**: episodic
- **内容**: 用户喜欢喝咖啡，不喜欢茶
- **权重**: 0.95
- **标签**: 偏好，饮品
- **创建时间**: 2026-03-16 12:00:00
- **更新时间**: 2026-03-16 12:00:00

## 记忆 ID: user_skill_001

- **类型**: proficiency
- **内容**: 用户熟悉 Python、Django 和 SQL
- **权重**: 0.9
- **标签**: 技能，编程
- **创建时间**: 2026-03-16 12:00:00
- **更新时间**: 2026-03-16 12:00:00
```

**Markdown 文件结构**:
```
.openclaw/
└── memory/
    ├── user_preference_001.md
    ├── user_skill_001.md
    └── associations/
        └── insight_001.md
```

**文件内容示例**:
```yaml
---
id: user_preference_001
type: episodic
content: 用户喜欢喝咖啡，不喜欢茶
weight: 0.95
tags:
  - 偏好
  - 饮品
created_at: "2026-03-16T12:00:00Z"
updated_at: "2026-03-16T12:00:00Z"
---

## 记忆内容

用户喜欢喝咖啡，不喜欢茶。

## 对话历史

User: 我喜欢喝咖啡
User: 我不喜欢茶
```

---

## 实战示例

### 示例 1: 完整工作流程

```bash
# 1. 启动 OpenClaw
openclaw start

# 2. 启用梦境引擎插件
openclaw plugin enable dream_engine

# 3. 开始对话
openclaw chat "我是一名软件工程师"

# 4. 继续对话
openclaw chat "我喜欢 Python 编程"

# 5. 用户退出，等待 1 小时
# (梦境引擎会自动触发 Review 梦境)

# 6. 再次对话
openclaw chat "你好，我有什么爱好？"
# 系统会回答："我了解到你是一名喜欢 Python 编程的软件工程师"
```

### 示例 2: 手动触发梦境

```bash
# 手动触发 Review 梦境
openclaw plugin trigger dream_engine.review

# 查看梦境状态
openclaw plugin status dream_engine

# 输出示例
{
  "name": "dream_engine",
  "enabled": true,
  "scheduler_status": "running",
  "last_dream_id": "dream_001"
}
```

### 示例 3: 查看记忆

```python
# Python 代码查看记忆
from openclaw.core import get_plugin

plugin = get_plugin("dream_engine")

# 获取所有记忆
memories = await plugin.store.list_memories(limit=10)
for m in memories:
    print(f"{m.id}: {m.type.value} (权重：{m.weight:.2f})")
```

**输出**:
```
test_001: episodic (权重：0.95)
test_002: profile (权重：0.90)
test_003: proficiency (权重：0.85)
```

---

## 常见问题

### Q1: 梦境引擎会占用多少资源？

**A**: 非常轻量级！
- **内存占用**: < 50MB
- **CPU 占用**: 仅在触发时 < 1%
- **存储占用**: 每条记忆 < 1KB

### Q2: 梦境引擎何时触发？

**A**: 默认在用户空闲时（03:00-06:00）
- 可以自定义时间窗口
- 可以手动触发

### Q3: 如何查看梦境日志？

**A**: 
```bash
openclaw plugin logs dream_engine --tail 100
```

### Q4: 数据是否持久化？

**A**: 取决于存储后端
- **memory**: 不持久化（重启丢失）
- **mongodb**: 持久化（推荐生产使用）
- **md_file**: 持久化（未来支持）

### Q5: 如何禁用梦境引擎？

**A**: 
```yaml
plugins:
  dream_engine:
    enabled: false
```

### Q6: 梦境引擎会影响性能吗？

**A**: 不会！
- 仅在用户空闲时运行
- 低优先级任务
- 不会阻塞用户操作

---

## 总结

### 接入步骤总结

1. ✅ **安装插件**: `cp -r dream_engine /path/to/openclaw_plugins/`
2. ✅ **配置插件**: 编辑 `config.dream_engine.yml`
3. ✅ **启用插件**: `openclaw plugin enable dream_engine`
4. ✅ **开始使用**: 梦境引擎会自动在用户空闲时触发

### 触发机制总结

- **自动触发**: 用户空闲时（可配置）
- **手动触发**: 通过 OpenClaw 命令或 API
- **三种类型**: Review / Integration / Association

### 作用效果总结

- **会话记忆增强**: 重要记忆权重提升
- **相似对话合并**: 消除冗余信息
- **跨领域联想**: 生成新见解

### 数据存储总结

- **内存**: 开发测试（不持久化）
- **MongoDB**: 生产环境（推荐）
- **.md 文件**: 未来支持（计划中）

---

**版本**: 1.0.0  
**发布日期**: 2026-03-16  
**状态**: ✅ 生产就绪
