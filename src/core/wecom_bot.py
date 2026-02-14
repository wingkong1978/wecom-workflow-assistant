#!/usr/bin/env python3
"""
企业微信机器人核心类
处理消息接收、解析和发送
"""

import time
import json
import requests
from typing import Dict, Any, Optional
from loguru import logger

from core.workflow_engine import WorkflowEngine
from core.excel_handler import get_excel_handler


class WeComBot:
    """企业微信机器人"""

    def __init__(self, config: Dict[str, Any], ai_assistant):
        """
        初始化企业微信机器人

        Args:
            config: 配置字典
            ai_assistant: AI 助手实例
        """
        self.config = config
        self.ai_assistant = ai_assistant
        self.workflow_engine = WorkflowEngine(config, ai_assistant)
        self.excel_handler = get_excel_handler()

        # 企业微信配置
        self.corp_id = config["wecom"]["corp_id"]
        self.agent_id = config["wecom"]["agent_id"]
        self.secret = config["wecom"]["secret"]

        # 访问令牌
        self.access_token = None
        self.token_expires = 0

        # 获取访问令牌
        self._refresh_access_token()

        logger.info(f"✅ 企业微信机器人初始化完成 (CorpID: {self.corp_id})")

    def _refresh_access_token(self) -> str:
        """
        刷新企业微信访问令牌

        Returns:
            访问令牌
        """
        # 检查令牌是否过期
        if self.access_token and time.time() < self.token_expires:
            return self.access_token

        url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken"
        params = {
            "corpid": self.corp_id,
            "corpsecret": self.secret
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get("errcode") == 0:
                self.access_token = data["access_token"]
                # 提前5分钟过期
                self.token_expires = time.time() + data["expires_in"] - 300
                logger.info("✅ 访问令牌刷新成功")
                return self.access_token
            else:
                logger.error(f"❌ 获取访问令牌失败: {data}")
                raise Exception(f"获取访问令牌失败: {data}")

        except Exception as e:
            logger.error(f"❌ 刷新访问令牌失败: {e}")
            raise

    def send_text_message(self, user_id: str, content: str) -> bool:
        """
        发送文本消息

        Args:
            user_id: 用户ID
            content: 消息内容

        Returns:
            是否发送成功
        """
        token = self._refresh_access_token()
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}"

        data = {
            "touser": user_id,
            "msgtype": "text",
            "agentid": self.agent_id,
            "text": {
                "content": content
            }
        }

        try:
            response = requests.post(url, json=data, timeout=30)
            response.raise_for_status()
            result = response.json()

            if result.get("errcode") == 0:
                logger.info(f"✅ 消息发送成功 -> {user_id}")
                return True
            else:
                logger.error(f"❌ 消息发送失败: {result}")
                return False

        except Exception as e:
            logger.error(f"❌ 发送消息失败: {e}")
            return False

    def send_markdown_message(self, user_id: str, content: str) -> bool:
        """
        发送 Markdown 消息

        Args:
            user_id: 用户ID
            content: Markdown 内容

        Returns:
            是否发送成功
        """
        token = self._refresh_access_token()
        url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}"

        data = {
            "touser": user_id,
            "msgtype": "markdown",
            "agentid": self.agent_id,
            "markdown": {
                "content": content
            }
        }

        try:
            response = requests.post(url, json=data, timeout=30)
            response.raise_for_status()
            result = response.json()

            if result.get("errcode") == 0:
                logger.info(f"✅ Markdown 消息发送成功 -> {user_id}")
                return True
            else:
                logger.error(f"❌ Markdown 消息发送失败: {result}")
                return False

        except Exception as e:
            logger.error(f"❌ 发送 Markdown 消息失败: {e}")
            return False

    def handle_message(self, message: Dict[str, Any]) -> str:
        """
        处理接收到的消息

        Args:
            message: 消息字典

        Returns:
            回复内容
        """
        msg_type = message.get("MsgType")
        user_id = message.get("FromUserName")
        content = message.get("Content", "")

        logger.info(f"📨 收到消息 [{msg_type}] from {user_id}: {content[:50]}...")

        # 文件消息处理
        if msg_type == "file":
            return self._handle_file_message(user_id, message)

        # 文本消息处理
        elif msg_type == "text":
            return self._handle_text_message(user_id, content)

        # 其他类型消息
        else:
            return f"暂不支持该类型消息: {msg_type}"

    def _handle_file_message(self, user_id: str, message: Dict[str, Any]) -> str:
        """
        处理文件消息（包括Excel文件）

        Args:
            user_id: 用户ID
            message: 消息字典

        Returns:
            回复内容
        """
        try:
            file_name = message.get("FileName", "")
            file_size = message.get("FileSize", 0)

            logger.info(f"📁 收到文件: {file_name} ({file_size} bytes)")

            # 检查是否是Excel文件
            if not file_name.lower().endswith(('.xlsx', '.xls')):
                return f"📁 收到文件: {file_name}\n\n⚠️ 目前仅支持 Excel 文件分析，请上传 .xlsx 或 .xls 格式的文件。"

            # 下载文件（这里需要实现实际下载逻辑）
            # 暂时返回提示
            return f"📁 收到 Excel 文件: {file_name}\n\n✅ 请发送分析指令，例如：\n• \"提取第2列的数据\"\n• \"查看文件摘要\"\n• \"分析第3列的统计信息\""

        except Exception as e:
            logger.error(f"❌ 处理文件消息失败: {e}")
            return f"❌ 文件处理失败: {str(e)}"

    def _handle_text_message(self, user_id: str, content: str) -> str:
        """
        处理文本消息

        Args:
            user_id: 用户ID
            content: 消息内容

        Returns:
            回复内容
        """
        # 1. 检查是否为 Excel 相关命令
        if self.excel_handler.is_excel_command(content):
            logger.info(f"📊 识别为 Excel 命令: {content[:50]}...")
            return self.excel_handler.handle_command(user_id, content)

        # 2. 使用 AI 分析用户意图
        intent = self.ai_assistant.analyze_intent(content)
        logger.info(f"🤖 意图识别: {intent}")

        # 3. 根据意图执行对应工作流
        if intent["type"] == "approval":
            # 审批工作流
            result = self.workflow_engine.start_approval_workflow(user_id, content, intent)
            return result

        elif intent["type"] == "task":
            # 任务管理工作流
            result = self.workflow_engine.start_task_workflow(user_id, content, intent)
            return result

        elif intent["type"] == "meeting":
            # 会议安排工作流
            result = self.workflow_engine.start_meeting_workflow(user_id, content, intent)
            return result

        elif intent["type"] == "reminder":
            # 提醒功能
            result = self.workflow_engine.set_reminder(user_id, content, intent)
            return result

        elif intent["type"] == "excel":
            # Excel 分析
            return self.excel_handler.handle_command(user_id, content)

        else:
            # 通用对话，使用 AI 回复
            reply = self.ai_assistant.chat(content, user_id)
            return reply
