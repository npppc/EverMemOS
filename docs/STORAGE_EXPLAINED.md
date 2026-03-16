# 梦境引擎 - 数据存储详解

## 📚 目录

1. [存储后端对比](#存储后端对比)
2. [内存存储](#内存存储)
3. [MongoDB 存储](#mongodb-存储)
4. [.md 文件存储](#md-文件存储)
5. [存储迁移](#存储迁移)
6. [最佳实践](#最佳实践)

---

## 存储后端对比

| 特性 | 内存 | MongoDB | .md 文件 |
|------|--|------|-- |--|
| **持久化** | ❌ 不持久化 | ✅ 持久化 | ✅ 持久化 |
| **速度** | ⚡ 超快 | 🚀 快 | 🐢 较慢 |
| **容量** | 📦 有限 | 📦 大容量 | 📦 中等 |
| **易用性** | ✅ 无需安装 | ⚠️ 需安装 MongoDB | ✅ 无需安装 |
| **搜索** | ⚡ 简单 | 🚀 高级 | ⚡ 简单 |
| **用途** | 开发测试 | 生产环境 | 文档化/分享 |

---

## 内存存储

### 配置

```yaml
plugins:
  dream_engine:
    storage: memory
```

### 使用场景

- ✅ 开发测试
- ✅ 快速原型
- ✅ 临时演示

### 数据结构

```python
# 内存中的数据结构
class MemoryMemoryStore:
    _memories = {}
    
    # 添加记忆
    _memories[memory_id] = {
        "id": memory_id,
        "type": "episodic",
        "content": "内容",
        "weight": 0.9,
        "tags": ["标签"],
        "created_at": timestamp,
        "updated_at": timestamp
    }
```

### 代码示例

```python
from plugins.memory_store_plugin import MemoryMemoryStore

# 创建存储
store = MemoryMemoryStore()

# 保存记忆
await store.save_memory(
    MemoryData(
        id="user_001",
        type=MemoryType.EPISODIC,
        content="用户喜欢 Python",
        tags=["技能", "编程"],
        weight=0.9
    )
)

# 查询记忆
memory = await store.get_memory("user_001")
```

---

## MongoDB 存储

### 配置

```yaml
plugins:
  dream_engine:
    storage: mongodb
    mongodb_uri: "mongodb://localhost:27017"
    database_name: "dream_engine"
```

### MongoDB 安装

#### Mac (Homebrew)
```bash
# 安装 MongoDB Community Edition
brew install mongodb-community

# 启动服务
brew services start mongodb-community

# 查看状态
brew services list | grep mongodb
```

#### Linux
```bash
# 安装 MongoDB
curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc |
  sudo gpg --dearmor -o /usr/share/keyrings/mongodb-server-7.0.gpg
echo "deb [ signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] \
  https://repo.mongodb.org/apt/ubuntu $(lsb_release -cs)/mongodb-org/7.0 \
  multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

sudo apt-get update
sudo apt-get install -y mongodb-org

# 启动 MongoDB
sudo systemctl start mongod
```

### 数据库结构

#### 集合 1: memories

```javascript
// MongoDB 集合：dream_engine.memories
db.memories.insertOne({
  "_id": ObjectId("661234567890abcdef123456"),
  "memory_id": "user_preference_001",
  "type": "episodic",
  "content": "用户喜欢喝咖啡",
  "summary": "饮品偏好",
  "weight": 0.95,
  "status": "active",
  "tags": ["偏好", "饮品"],
  "metadata": {
    "source": "conversation",
    "session_id": "session_001"
  },
  "created_at": ISODate("2026-03-16T12:00:00Z"),
  "updated_at": ISODate("2026-03-16T12:00:00Z")
});
```

#### 集合 2: weights

```javascript
// MongoDB 集合：dream_engine.weights
db.weights.insertOne({
  "memory_id": "user_preference_001",
  "weight": 0.95,
  "recency_score": 0.95,
  "frequency_score": 0.8,
  "feedback_score": 1.0,
  "sentiment_score": 0.9,
  "importance_score": 0.9
});
```

#### 集合 3: embeddings (向量索引)

```javascript
// MongoDB 集合：dream_engine.embeddings
db.embeddings.insertOne({
  "memory_id": "user_preference_001",
  "embedding": [
    0.0123, -0.0456, 0.0789, 0.0234, 
    ...  // 384 维向量
  ]
});
```

### 索引优化

```javascript
// 创建索引
db.memories.createIndex({"memory_id": 1}, {unique: true});
db.memories.createIndex({"type": 1});
db.memories.createIndex({"weight": -1});
db.memories.createIndex({"created_at": -1});
db.memories.createIndex({"tags": 1});

db.weights.createIndex({"memory_id": 1}, {unique: true});
```

### 查询示例

```javascript
// 查询特定类型的记忆
db.memories.find({"type": "episodic"}).toArray();

// 查询权重高的记忆
db.memories.find({"weight": {"$gte": 0.9}}).toArray();

// 查询特定标签的记忆
db.memories.find({"tags": {"$in": ["偏好", "饮品"]}}).toArray();

// 查询最近的 10 条记忆
db.memories.find().sort({"created_at": -1}).limit(10);
```

### 代码示例

```python
from plugins.mongodb_store_plugin import MongoDBMemoryStore

# 创建存储
store = MongoDBMemoryStore(
    mongodb_uri="mongodb://localhost:27017",
    database_name="dream_engine"
)

# 保存记忆
await store.save_memory(
    MemoryData(
        id="user_002",
        type=MemoryType.PROFILE,
        content="用户是一名软件工程师",
        tags=["职业", "技能"],
        weight=0.95
    )
)

# 查询记忆
memories = await store.list_memories(
    memory_type=MemoryType.PROFILE,
    limit=10
)
```

---

## .md 文件存储

### 配置

```yaml
plugins:
  dream_engine:
    storage: md_file
    md_dir: "./.openclaw/memory"
```

### 目录结构

```
.openclaw/
└── memory/
    ├── user_preference_001.md
    ├── user_skill_001.md
    ├── associations/
    │   └── insight_001.md
    └── weights/
        └── weights.md
```

### 记忆文件格式

```markdown
---
id: user_preference_001
type: episodic
content: 用户喜欢喝咖啡，不喜欢茶
summary: 饮品偏好
weight: 0.95
status: active
tags:
  - 偏好
  - 饮品
metadata:
  source: conversation
  session_id: session_001
created_at: "2026-03-16T12:00:00Z"
updated_at: "2026-03-16T12:00:00Z"
---

## 记忆内容

用户喜欢喝咖啡，不喜欢茶。

## 对话历史

User: 我喜欢喝咖啡
User: 我不喜欢茶

## 关联记忆

- [[user_skill_001]] - 技能关联
- [[insight_001]] - 见解关联

## 权重信息

- 总体权重：0.95
- 时效性：0.95
- 频率：0.8
- 反馈：1.0
- 情感：0.9
- 重要性：0.9
```

### 关联记忆文件

```markdown
---
id: insight_001
type: insight
content: 用户在学习深度学习，可能需要在长时间学习中休息
confidence: 0.8
connections:
  - 深度学习
  - 咖啡
created_at: "2026-03-16T12:00:00Z"
source_memory: user_preference_001
source_memory: user_skill_001
---

## 关联分析

通过联想两个记忆：
- "用户喜欢喝咖啡"
- "用户在学习深度学习"

生成见解："用户可能需要在长时间深度学习过程中休息，
通过喝咖啡来提神。"

置信度：0.8

## 相关记忆

- [[user_preference_001]] - 原始记忆 1
- [[user_skill_001]] - 原始记忆 2
```

### 权重信息文件

```yaml
# .openclaw/memory/weights/weights.md

user_preference_001:
  memory_id: user_preference_001
  weight: 0.95
  recency_score: 0.95
  frequency_score: 0.8
  feedback_score: 1.0
  sentiment_score: 0.9
  importance_score: 0.9

user_skill_001:
  memory_id: user_skill_001
  weight: 0.9
  recency_score: 0.9
  frequency_score: 0.7
  feedback_score: 0.9
  sentiment_score: 0.8
  importance_score: 0.9
```

---

## 存储迁移

### 从内存迁移到 MongoDB

```python
from plugins.memory_store_plugin import MemoryMemoryStore
from plugins.mongodb_store_plugin import MongoDBMemoryStore

# 1. 从内存存储加载数据
memory_store = MemoryMemoryStore()
memories = await memory_store.list_memories(limit=1000)

# 2. 创建 MongoDB 存储
mongodb_store = MongoDBMemoryStore(
    mongodb_uri="mongodb://localhost:27017",
    database_name="dream_engine"
)

# 3. 迁移数据
for memory in memories:
    await mongodb_store.save_memory(memory)
    print(f"迁移完成：{memory.id}")
```

### 从 MongoDB 迁移到 .md 文件

```python
from plugins.mongodb_store_plugin import MongoDBMemoryStore

async def migrate_to_md_files():
    store = MongoDBMemoryStore(
        mongodb_uri="mongodb://localhost:27017",
        database_name="dream_engine"
    )
    
    memories = await store.list_memories(limit=1000)
    
    for memory in memories:
        # 生成文件路径
        file_path = f"./.openclaw/memory/{memory.id}.md"
        
        # 生成 Markdown 内容
        content = generate_markdown(memory)
        
        # 保存文件
        save_to_file(file_path, content)
        print(f"迁移完成：{memory.id}")

def generate_markdown(memory):
    return f"""---
id: {memory.id}
type: {memory.type.value}
content: {memory.content}
weight: {memory.weight}
tags:
  {chr(10).join([f'  - {tag}' for tag in memory.tags])}
created_at: "{memory.created_at.isoformat()}"
---
"""
```

---

## 最佳实践

### ✅ 推荐

1. **开发测试**: 使用内存存储
2. **生产环境**: 使用 MongoDB 存储
3. **文档化需求**: 使用 .md 文件存储
4. **定期备份**: MongoDB 定期备份数据
5. **监控存储**: 监控存储使用情况

### ❌ 避免

1. **生产环境**: 不使用内存存储
2. **未测试**: 不测试 MongoDB 连接
3. **未规划**: 不规划文件存储目录
4. **忽略**: 忽略存储性能问题

---

## 性能对比

### 内存存储
- **写入速度**: ~10,000 条/秒
- **读取速度**: ~50,000 条/秒
- **最大容量**: ~100 万条
- **适用场景**: 小型项目，开发测试

### MongoDB 存储
- **写入速度**: ~1,000 条/秒
- **读取速度**: ~10,000 条/秒
- **最大容量**: 亿级
- **适用场景**: 生产环境，大型项目

### .md 文件存储
- **写入速度**: ~100 条/秒
- **读取速度**: ~1,000 条/秒
- **最大容量**: ~10 万条
- **适用场景**: 文档化，分享，版本控制

---

**版本**: 1.0.0  
**更新日期**: 2026-03-16  
**状态**: ✅ 生产就绪
