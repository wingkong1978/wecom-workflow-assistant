#!/usr/bin/env python3
"""
企业微信工作流助手 - 主入口
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.wecom_bot import WeComBot
from core.ai_assistant import AIAssistant
from api.server import create_app
from utils.config import load_config
from utils.logger import setup_logger


def main():
    """主函数"""
    # 加载配置
    config = load_config()
    
    # 设置日志
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("🚀 企业微信工作流助手启动")
    logger.info("=" * 60)
    
    # 初始化 AI 助手
    ai_assistant = AIAssistant(config)
    logger.info("✅ AI 助手初始化完成")
    
    # 初始化企业微信机器人
    wecom_bot = WeComBot(config, ai_assistant)
    logger.info("✅ 企业微信机器人初始化完成")
    
    # 创建 Flask 应用
    app = create_app(wecom_bot, config)
    
    # 启动服务
    host = config.get("server", {}).get("host", "0.0.0.0")
    port = config.get("server", {}).get("port", 5000)
    debug = config.get("server", {}).get("debug", False)
    
    logger.info(f"🌐 启动 Web 服务: http://{host}:{port}")
    logger.info("=" * 60)
    
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    main()
