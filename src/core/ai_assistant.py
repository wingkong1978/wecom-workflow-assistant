#!/usr/bin/env python3
"""
Claude AI 助手
集成 Claude API 提供智能能力
"""

import json
import requests
from typing import Dict, Any, List, Optional
from loguru import logger


class AIAssistant:
    """Claude AI 助手"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化 AI 助手
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.api_key = config["claude"]["api_key"]
        self.base_url = config["claude"].get("base_url", "https://api.anthropic.com")
        self.model = config["claude"].get("model", "claude-sonnet-4-5")
        
        # 对话历史（简单实现，生产环境建议使用数据库）
        self.conversations: Dict[str, List[Dict]] = {}
        
        logger.info(f"✅ AI 助手初始化完成 (Model: {self.model})")
    
    def _call_api(self, messages: List[Dict], max_tokens: int = 2000) -> str:
        """
        调用 Claude API
        
        Args:
            messages: 消息列表
            max_tokens: 最大返回token数
            
        Returns:
            AI 回复内容
        """
        url = f"{self.base_url}/v1/messages"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": messages
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=120)
            response.raise_for_status()
            result = response.json()
            
            if "content" in result and len(result["content"]) > 0:
                return result["content"][0]["text"]
            else:
                logger.error(f"❌ API 返回格式异常: {result}")
                return "抱歉，我暂时无法处理您的请求。"
        
        except requests.exceptions.Timeout:
            logger.error("❌ API 请求超时")
            return "请求超时，请稍后重试。"
        
        except Exception as e:
            logger.error(f"❌ API 调用失败: {e}")
            return f"服务异常: {str(e)}"
    
    def analyze_intent(self, content: str) -> Dict[str, Any]:
        """
        分析用户意图
        
        Args:
            content: 用户输入内容
            
        Returns:
            意图识别结果
        """
        prompt = f"""
请分析以下用户输入的意图，返回JSON格式结果：

用户输入: "{content}"

可能的意图类型：
- approval: 审批相关（如报销审批、请假审批）
- task: 任务管理（如分配任务、查看任务）
- meeting: 会议安排（如预订会议室、安排会议）
- reminder: 提醒设置（如设置提醒、定时任务）
- query: 信息查询（如查询数据、搜索信息）
- chat: 普通对话（如问候、闲聊）

请返回以下格式的JSON：
{{
    "type": "意图类型",
    "confidence": 0.95,
    "entities": {{
        "time": "时间",
        "person": "相关人员",
        "topic": "主题"
    }},
    "action": "具体动作"
}}
"""
        
        messages = [{"role": "user", "content": prompt}]
        
        try:
            result = self._call_api(messages, max_tokens=500)
            # 解析 JSON
            import re
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                intent = json.loads(json_match.group())
                return intent
            else:
                return {"type": "chat", "confidence": 0.5}
        
        except Exception as e:
            logger.error(f"❌ 意图分析失败: {e}")
            return {"type": "chat", "confidence": 0.5}
    
    def chat(self, content: str, user_id: str, context: str = "") -> str:
        """
        通用对话
        
        Args:
            content: 用户输入
            user_id: 用户ID
            context: 上下文信息
            
        Returns:
            AI 回复
        """
        # 获取对话历史
        history = self.conversations.get(user_id, [])
        
        # 构建系统提示
        system_prompt = """你是企业微信工作流助手，一个智能办公助手。你可以帮助用户：
1. 处理审批流程
2. 管理任务
3. 安排会议
4. 设置提醒
5. 回答企业相关问题

请用专业、友好的语气回复用户。"""
        
        # 构建消息列表
        messages = [{"role": "user", "content": system_prompt}]
        
        # 添加历史对话（最近5轮）
        for msg in history[-10:]:
            messages.append(msg)
        
        # 添加当前消息
        current_msg = f"{context}\n\n用户: {content}" if context else content
        messages.append({"role": "user", "content": current_msg})
        
        # 调用 API
        reply = self._call_api(messages)
        
        # 保存对话历史
        history.append({"role": "user", "content": content})
        history.append({"role": "assistant", "content": reply})
        self.conversations[user_id] = history[-20:]  # 保留最近20条
        
        return reply
    
    def generate_summary(self, content: str) -> str:
        """
        生成摘要
        
        Args:
            content: 长文本内容
            
        Returns:
            摘要
        """
        prompt = f"请对以下内容生成简短摘要（100字以内）：\n\n{content}"
        messages = [{"role": "user", "content": prompt}]
        return self._call_api(messages, max_tokens=200)
    
    def generate_report(self, data: Dict[str, Any], report_type: str = "daily") -> str:
        """
        生成报告
        
        Args:
            data: 数据字典
            report_type: 报告类型（daily/weekly/monthly）
            
        Returns:
            报告内容
        """
        type_names = {
            "daily": "日报",
            "weekly": "周报",
            "monthly": "月报"
        }
        
        prompt = f"""
请根据以下数据生成一份{type_names.get(report_type, '报告')}：

数据：
{json.dumps(data, ensure_ascii=False, indent=2)}

要求：
1. 标题醒目
2. 结构清晰
3. 突出关键数据
4. 使用Markdown格式
"""
        
        messages = [{"role": "user", "content": prompt}]
        return self._call_api(messages, max_tokens=2000)
