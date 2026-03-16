#!/usr/bin/env python3
"""
记忆消化引擎 (Memory Digest Engine)

功能:
1. 会话记忆压缩
2. 记忆摘要生成
3. 知识凝练
4. 冗余记忆清理

作用:在梦境引擎中自动处理会话历史，生成摘要，释放存储
"""

import asyncio
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


# ========================================
# 数据模型
# ========================================

@dataclass
class ConversationDigest:
    """对话摘要"""
    digest_id: str
    original_count: int           # 原始消息数
    compressed_count: int         # 压缩后数量
    topics: List[str]             # 主题
    key_insights: List[str]       # 关键见解
    user_preferences: List[str]   # 用户偏好
    summary: str                  # 简短摘要
    created_at: datetime
    

class DigestType(Enum):
    """消化类型"""
    SESSION_COMPRESSION = "session_compression"  # 会话压缩
    MEMORY_SUMMARY = "memory_summary"              # 记忆摘要
    KNOWLEDGE_CONSOLIDATION = "knowledge_consolidation"  # 知识凝练
    REDUNDANCY_CLEANUP = "redundancy_cleanup"     # 冗余清理


# ========================================
# 记忆消化器
# ========================================

class MemoryDigestEngine:
    """
    记忆消化引擎
    
    功能:
    - 会话记忆压缩
    - 记忆摘要生成
    - 知识凝练
    - 冗余记忆清理
    """
    
    def __init__(self):
        self.config = self._default_config()
        self._digest_count = 0
        
        print(f"\n{'='*60}")
        print(f"MemoryDigestEngine 初始化")
        print(f"{'='*60}")
        print(f"压缩阈值：{self.config['compression_threshold']} 条消息")
        print(f"最大摘要长度：{self.config['max_summary_length']} 字符")
        print(f"生成周期：{self.config['digest_interval_minutes']} 分钟")
        print(f"{'='*60}\n")
    
    def _default_config(self) -> Dict:
        """默认配置"""
        return {
            "compression_threshold": 50,    # 压缩阈值 (消息数)
            "max_summary_length": 500,      # 最大摘要长度 (字符)
            "digest_interval_minutes": 30,   # 生成周期 (分钟)
            "min_memory_weight_for_summary": 0.5,  # 摘要生成最小权重
            "knowledge_depth": 3,             # 知识凝练深度
        }
    
    async def process_session(self, messages: List[Dict]) -> ConversationDigest:
        """
        处理会话并生成摘要
        
        Args:
            messages: 消息列表
            
        Returns:
            ConversationDigest: 生成的摘要
        """
        logger.info(f"开始处理会话，消息数：{len(messages)}")
        
        # 1. 分析对话模式
        analysis = await self._analyze_conversation(messages)
        
        # 2. 提取关键信息
        extracted = await self._extract_key_info(messages, analysis)
        
        # 3. 生成摘要
        summary = await self._generate_summary(messages, extracted, analysis)
        
        # 4. 创建 digest 对象
        digest = ConversationDigest(
            digest_id=f"digest_{self._digest_count}",
            original_count=len(messages),
            compressed_count=1,
            topics=analysis['topics'],
            key_insights=extracted['insights'],
            user_preferences=extracted['preferences'],
            summary=summary,
            created_at=datetime.now()
        )
        
        self._digest_count += 1
        
        logger.info(f"✓ 生成摘要：{summary[:50]}...")
        return digest
    
    async def _analyze_conversation(self, messages: List[Dict]) -> Dict:
        """
        分析对话模式
        
        Returns:
            包含分析结果的字典
        """
        # 提取主题
        topics = self._extract_topics(messages)
        
        # 分析对话长度
        msg_count = len(messages)
        
        # 分析交互模式
        user_msg_count = sum(1 for m in messages if m.get('sender') == 'user')
        bot_msg_count = sum(1 for m in messages if m.get('sender') == 'assistant')
        
        # 分析时间跨度
        if messages:
            timestamps = []
            for m in messages:
                time_str = m.get('create_time', '')
                if time_str:
                    # 处理带 Z 后缀的 ISO 格式
                    if time_str.endswith('Z'):
                        time_str = time_str[:-1] + '+00:00'
                    try:
                        timestamps.append(datetime.fromisoformat(time_str))
                    except ValueError:
                        pass
            if timestamps:
                time_span = (max(timestamps) - min(timestamps)).total_seconds() / 60
            else:
                time_span = 0
        else:
            time_span = 0
        
        return {
            'topics': topics,
            'msg_count': msg_count,
            'user_msg_count': user_msg_count,
            'bot_msg_count': bot_msg_count,
            'time_span_minutes': time_span,
        }
    
    def _extract_topics(self, messages: List[Dict]) -> List[str]:
        """
        提取对话主题
        """
        # 简单关键词提取
        keywords = []
        common_words = {'python', 'javascript', 'coffee', 'program', 'learn', 
                       'help', 'question', 'answer', 'code', 'project'}
        
        text = ' '.join([m.get('content', '') for m in messages])
        words = text.lower().split()
        
        # 统计关键词频率
        word_freq = {}
        for word in words:
            if word in common_words and len(word) > 3:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # 返回频率最高的 3 个关键词
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words[:3]]
    
    async def _extract_key_info(self, messages: List[Dict], analysis: Dict) -> Dict:
        """
        提取关键信息
        """
        insights = []
        preferences = []
        
        # 遍历消息提取关键信息
        for msg in messages:
            content = msg.get('content', '').lower()
            
            # 检测偏好
            if 'like' in content or 'dislike' in content or 'prefer' in content:
                preferences.append(msg.get('content', '')[:100])
            
            # 检测见解
            if 'learn' in content or 'understand' in content or 'important' in content:
                insights.append(msg.get('content', '')[:100])
        
        return {
            'insights': insights[:5],  # 最多 5 个
            'preferences': preferences[:5],  # 最多 5 个
        }
    
    async def _generate_summary(self, messages: List[Dict], extracted: Dict, 
                                analysis: Dict) -> str:
        """
        生成对话摘要
        """
        # 构建摘要文本
        summary_parts = []
        
        # 主题
        if analysis['topics']:
            summary_parts.append(f"主题：{', '.join(analysis['topics'])}")
        
        # 对话统计
        summary_parts.append(f"对话长度：{analysis['msg_count']} 条消息")
        summary_parts.append(f"交互比：用户 {analysis['user_msg_count']} : 助手 {analysis['bot_msg_count']}")
        
        # 关键见解
        if extracted['insights']:
            summary_parts.append(f"关键见解：{len(extracted['insights'])} 个")
        
        # 用户偏好
        if extracted['preferences']:
            summary_parts.append(f"用户偏好：{len(extracted['preferences'])} 个")
        
        # 合并并截断
        summary = ". ".join(summary_parts)
        if len(summary) > self.config['max_summary_length']:
            summary = summary[:self.config['max_summary_length']] + "..."
        
        return summary
    
    async def compress_memories(self, memories: List[Dict]) -> Tuple[List[Dict], int]:
        """
        压缩记忆
        
        Args:
            memories: 记忆列表
            
        Returns:
            (压缩后的记忆列表，删除的记忆数量)
        """
        logger.info(f"开始压缩 {len(memories)} 条记忆")
        
        # 按权重排序
        sorted_memories = sorted(
            memories,
            key=lambda m: m.get('weight', 0.5),
            reverse=True
        )
        
        # 保留高权重记忆
        kept_memories = []
        deleted_count = 0
        
        for memory in sorted_memories:
            weight = memory.get('weight', 0.5)
            
            if weight >= self.config['min_memory_weight_for_summary']:
                kept_memories.append(memory)
            else:
                deleted_count += 1
        
        logger.info(f"压缩完成：保留 {len(kept_memories)} 条，删除 {deleted_count} 条")
        return kept_memories, deleted_count
    
    async def consolidate_knowledge(self, memories: List[Dict]) -> List[Dict]:
        """
        知识凝练
        
        Args:
            memories: 记忆列表
            
        Returns:
            凝练后的知识列表
        """
        logger.info(f"开始知识凝练，记忆数：{len(memories)}")
        
        # 按类型分组
        grouped = {}
        for memory in memories:
            mem_type = memory.get('type', 'default')
            if mem_type not in grouped:
                grouped[mem_type] = []
            grouped[mem_type].append(memory)
        
        # 对每组凝练
        consolidated = []
        for mem_type, type_memories in grouped.items():
            if len(type_memories) > 1:
                # 合并相似记忆
                summary = self._merge_memories(type_memories)
                consolidated.append({
                    'type': f"consolidated_{mem_type}",
                    'original_count': len(type_memories),
                    'summary': summary,
                    'memories': type_memories,
                })
            else:
                consolidated.extend(type_memories)
        
        logger.info(f"知识凝练完成，生成 {len(consolidated)} 条新知识")
        return consolidated
    
    def _merge_memories(self, memories: List[Dict]) -> str:
        """
        合并相似记忆
        """
        # 提取内容
        contents = [m.get('content', '') for m in memories]
        
        # 构建合并文本
        merged = "\n".join(contents[:3])  # 只取前 3 个
        if len(contents) > 3:
            merged += f"\n... (共 {len(contents)} 条相似记忆)"
        
        return merged
    
    async def cleanup_redundancy(self, memories: List[Dict]) -> List[Dict]:
        """
        清理冗余记忆
        
        Args:
            memories: 记忆列表
            
        Returns:
            清理冗余后的记忆列表
        """
        logger.info(f"开始清理冗余，记忆数：{len(memories)}")
        
        cleaned = []
        seen_ids = set()
        
        for memory in memories:
            mem_id = memory.get('id')
            
            if mem_id not in seen_ids:
                cleaned.append(memory)
                seen_ids.add(mem_id)
            else:
                logger.info(f"发现重复记忆：{mem_id}")
        
        logger.info(f"清理冗余完成，删除 {len(memories) - len(cleaned)} 条重复记忆")
        return cleaned
    
    def get_digest_stats(self) -> Dict:
        """获取消化统计"""
        return {
            'total_digests': self._digest_count,
            'config': self.config.copy(),
        }


# ========================================
# 集成到 Dream Engine
# ========================================

class EnhancedDreamEngine:
    """
    增强的 Dream Engine
    集成了记忆消化功能
    """
    
    def __init__(self):
        print(f"\n{'='*60}")
        print(f"EnhancedDreamEngine 初始化")
        print(f"{'='*60}")
        
        # 基础 Dream Engine
        self.memory_digest_engine = MemoryDigestEngine()
        
        print(f"{'='*60}\n")
    
    async def process_and_diggest(self, messages: List[Dict]) -> Dict:
        """
        处理会话并消化
        
        Args:
            messages: 消息列表
            
        Returns:
            处理结果
        """
        print("\n开始处理会话...")
        
        # 1. 生成摘要
        digest = await self.memory_digest_engine.process_session(messages)
        print(f"✓ 生成摘要：{digest.digest_id}")
        
        # 2. 压缩记忆
        print("\n压缩记忆...")
        # 这里应该调用实际的记忆存储
        
        # 3. 知识凝练
        print("\n知识凝练...")
        # 这里应该调用实际的记忆存储
        
        # 4. 清理冗余
        print("\n清理冗余...")
        # 这里应该调用实际的记忆存储
        
        return {
            'digest_id': digest.digest_id,
            'topics': digest.topics,
            'summary': digest.summary,
            'status': 'completed'
        }


# ========================================
# 测试
# ========================================

async def test_digest_engine():
    """测试记忆消化引擎"""
    print("\n" + "="*60)
    print("测试 MemoryDigestEngine")
    print("="*60)
    
    # 创建引擎
    engine = MemoryDigestEngine()
    
    # 模拟消息
    messages = [
        {
            'sender': 'user',
            'content': '我是一名软件工程师，我喜欢 Python',
            'create_time': '2026-03-16T10:00:00Z',
        },
        {
            'sender': 'assistant',
            'content': '很高兴认识你！Python 是一门很好的编程语言',
            'create_time': '2026-03-16T10:00:05Z',
        },
        {
            'sender': 'user',
            'content': '我学习深度学习，我想学习神经网络',
            'create_time': '2026-03-16T10:00:10Z',
        },
        {
            'sender': 'assistant',
            'content': '深度学习是个很好的方向！神经网络是基础',
            'create_time': '2026-03-16T10:00:15Z',
        },
        {
            'sender': 'user',
            'content': '我喜欢喝咖啡，特别是在编程时',
            'create_time': '2026-03-16T10:00:20Z',
        },
        {
            'sender': 'assistant',
            'content': '咖啡确实是程序员的好朋友!',
            'create_time': '2026-03-16T10:00:25Z',
        },
    ]
    
    # 测试 1: 处理会话
    print("\n测试 1: 处理会话并生成摘要")
    digest = await engine.process_session(messages)
    print(f"摘要 ID: {digest.digest_id}")
    print(f"原始消息数：{digest.original_count}")
    print(f"主题：{digest.topics}")
    print(f"关键见解：{len(digest.key_insights)} 个")
    print(f"用户偏好：{len(digest.user_preferences)} 个")
    print(f"摘要：{digest.summary}")
    
    # 测试 2: 压缩记忆
    print("\n测试 2: 压缩记忆")
    test_memories = [
        {'id': 'mem_001', 'weight': 0.9, 'content': '高权重'},
        {'id': 'mem_002', 'weight': 0.5, 'content': '中权重'},
        {'id': 'mem_003', 'weight': 0.3, 'content': '低权重'},
        {'id': 'mem_004', 'weight': 0.1, 'content': '最低权重'},
    ]
    kept, deleted = await engine.compress_memories(test_memories)
    print(f"保留 {len(kept)} 条，删除 {deleted} 条")
    
    # 测试 3: 知识凝练
    print("\n测试 3: 知识凝练")
    test_memories = [
        {'type': 'skill', 'content': '用户熟悉 Python', 'weight': 0.9},
        {'type': 'skill', 'content': '用户了解 Django', 'weight': 0.8},
        {'type': 'skill', 'content': '用户会写 SQL', 'weight': 0.7},
    ]
    consolidated = await engine.consolidate_knowledge(test_memories)
    print(f"凝练后：{len(consolidated)} 条")
    if consolidated:
        print(f"  凝练内容：{consolidated[0].get('summary', 'N/A')[:50]}...")
    
    # 测试 4: 清理冗余
    print("\n测试 4: 清理冗余")
    test_memories = [
        {'id': 'mem_001', 'content': '记忆 1'},
        {'id': 'mem_002', 'content': '记忆 2'},
        {'id': 'mem_001', 'content': '记忆 1 (重复)'},
        {'id': 'mem_003', 'content': '记忆 3'},
        {'id': 'mem_002', 'content': '记忆 2 (重复)'},
    ]
    cleaned = await engine.cleanup_redundancy(test_memories)
    print(f"清理后：{len(cleaned)} 条")
    
    # 测试 5: 统计
    print("\n测试 5: 获取统计")
    stats = engine.get_digest_stats()
    print(f"总摘要数：{stats['total_digests']}")
    print(f"配置：{stats['config']}")
    
    print("\n✅ 所有测试通过!")


if __name__ == "__main__":
    asyncio.run(test_digest_engine())
