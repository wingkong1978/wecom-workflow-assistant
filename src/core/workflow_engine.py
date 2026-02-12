#!/usr/bin/env python3
"""
工作流引擎
管理各种业务流程
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger


class WorkflowEngine:
    """工作流引擎"""
    
    def __init__(self, config: Dict[str, Any], ai_assistant):
        """
        初始化工作流引擎
        
        Args:
            config: 配置字典
            ai_assistant: AI 助手实例
        """
        self.config = config
        self.ai_assistant = ai_assistant
        
        # 工作流状态存储（生产环境建议使用数据库）
        self.workflows: Dict[str, Dict] = {}
        self.reminders: Dict[str, list] = {}
        
        logger.info("✅ 工作流引擎初始化完成")
    
    def start_approval_workflow(self, user_id: str, content: str, intent: Dict) -> str:
        """
        启动审批工作流
        
        Args:
            user_id: 用户ID
            content: 消息内容
            intent: 意图识别结果
            
        Returns:
            处理结果
        """
        logger.info(f"🔄 启动审批工作流 - {user_id}")
        
        # 提取审批信息
        entities = intent.get("entities", {})
        topic = entities.get("topic", "未指定")
        
        # 生成审批单号
        approval_id = f"APP{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 保存工作流状态
        self.workflows[approval_id] = {
            "type": "approval",
            "applicant": user_id,
            "topic": topic,
            "status": "pending",
            "created_at": datetime.now(),
            "content": content
        }
        
        # 生成回复
        reply = f"""📋 审批申请已创建

审批单号：{approval_id}
申请事项：{topic}
申请人：{user_id}
状态：待审批

请补充以下信息：
1. 审批金额（如适用）
2. 审批原因/备注
3. 需要谁审批

回复"提交"完成申请，或回复"取消"放弃。"""
        
        return reply
    
    def start_task_workflow(self, user_id: str, content: str, intent: Dict) -> str:
        """
        启动任务管理工作流
        
        Args:
            user_id: 用户ID
            content: 消息内容
            intent: 意图识别结果
            
        Returns:
            处理结果
        """
        logger.info(f"🔄 启动任务工作流 - {user_id}")
        
        entities = intent.get("entities", {})
        topic = entities.get("topic", "未命名任务")
        
        # 生成任务ID
        task_id = f"TASK{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 保存任务
        self.workflows[task_id] = {
            "type": "task",
            "creator": user_id,
            "title": topic,
            "status": "created",
            "created_at": datetime.now(),
            "assignee": None,
            "deadline": None
        }
        
        reply = f"""✅ 任务已创建

任务ID：{task_id}
任务标题：{topic}
创建人：{user_id}
状态：待分配

请指定：
1. 任务负责人（@相关人员）
2. 截止日期（如：明天下午5点）
3. 任务优先级（高/中/低）

回复"分配给 @张三 明天下午5点 高优先级"完成设置。"""
        
        return reply
    
    def start_meeting_workflow(self, user_id: str, content: str, intent: Dict) -> str:
        """
        启动会议安排工作流
        
        Args:
            user_id: 用户ID
            content: 消息内容
            intent: 意图识别结果
            
        Returns:
            处理结果
        """
        logger.info(f"🔄 启动会议工作流 - {user_id}")
        
        entities = intent.get("entities", {})
        topic = entities.get("topic", "未命名会议")
        time_str = entities.get("time", "待定")
        
        # 生成会议ID
        meeting_id = f"MT{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 保存会议信息
        self.workflows[meeting_id] = {
            "type": "meeting",
            "organizer": user_id,
            "topic": topic,
            "time": time_str,
            "status": "planning",
            "participants": [],
            "room": None
        }
        
        reply = f"""📅 会议安排

会议ID：{meeting_id}
会议主题：{topic}
时间：{time_str}
组织者：{user_id}

请补充：
1. 参会人员（@相关人员）
2. 会议室（如：301会议室）
3. 会议时长（如：1小时）

回复"确认"发送会议邀请。"""
        
        return reply
    
    def set_reminder(self, user_id: str, content: str, intent: Dict) -> str:
        """
        设置提醒
        
        Args:
            user_id: 用户ID
            content: 消息内容
            intent: 意图识别结果
            
        Returns:
            处理结果
        """
        logger.info(f"⏰ 设置提醒 - {user_id}")
        
        entities = intent.get("entities", {})
        time_str = entities.get("time", "")
        topic = entities.get("topic", "提醒事项")
        
        # 解析时间（简化实现）
        reminder_time = self._parse_time(time_str)
        
        if not reminder_time:
            return "⚠️ 无法识别提醒时间，请使用格式：明天上午9点、30分钟后、今天下午3点"
        
        # 保存提醒
        if user_id not in self.reminders:
            self.reminders[user_id] = []
        
        reminder_id = f"RM{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.reminders[user_id].append({
            "id": reminder_id,
            "topic": topic,
            "time": reminder_time,
            "created_at": datetime.now()
        })
        
        time_desc = reminder_time.strftime("%Y-%m-%d %H:%M")
        
        reply = f"""⏰ 提醒已设置

提醒ID：{reminder_id}
提醒内容：{topic}
提醒时间：{time_desc}

我会在指定时间提醒您！"""
        
        return reply
    
    def _parse_time(self, time_str: str) -> Optional[datetime]:
        """
        解析时间字符串
        
        Args:
            time_str: 时间描述
            
        Returns:
            datetime 对象或 None
        """
        now = datetime.now()
        
        # 简单时间解析（生产环境建议使用 dateparser 库）
        if "明天" in time_str:
            base = now + timedelta(days=1)
            if "上午" in time_str:
                return base.replace(hour=9, minute=0)
            elif "下午" in time_str:
                return base.replace(hour=14, minute=0)
        
        elif "今天" in time_str or "下午" in time_str or "上午" in time_str:
            if "下午3点" in time_str or "下午三点" in time_str:
                return now.replace(hour=15, minute=0)
            elif "上午9点" in time_str or "上午九点" in time_str:
                return now.replace(hour=9, minute=0)
        
        elif "分钟后" in time_str or "分钟后" in time_str:
            try:
                minutes = int(time_str.replace("分钟后", "").replace("分钟后", "").strip())
                return now + timedelta(minutes=minutes)
            except:
                pass
        
        elif "小时后" in time_str:
            try:
                hours = int(time_str.replace("小时后", "").strip())
                return now + timedelta(hours=hours)
            except:
                pass
        
        return None
    
    def get_workflow_status(self, workflow_id: str) -> Optional[Dict]:
        """
        获取工作流状态
        
        Args:
            workflow_id: 工作流ID
            
        Returns:
            工作流状态
        """
        return self.workflows.get(workflow_id)
    
    def list_user_workflows(self, user_id: str) -> list:
        """
        列出用户的工作流
        
        Args:
            user_id: 用户ID
            
        Returns:
            工作流列表
        """
        return [
            wf for wf in self.workflows.values()
            if wf.get("applicant") == user_id or wf.get("creator") == user_id or wf.get("organizer") == user_id
        ]
