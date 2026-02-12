#!/usr/bin/env python3
"""
日志工具
"""

import sys
from pathlib import Path
from loguru import logger


def setup_logger():
    """
    设置日志
    
    Returns:
        logger 实例
    """
    # 移除默认处理器
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO",
        colorize=True
    )
    
    # 添加文件输出
    log_path = Path("logs")
    log_path.mkdir(exist_ok=True)
    
    logger.add(
        log_path / "app.log",
        rotation="10 MB",
        retention="7 days",
        encoding="utf-8",
        level="INFO"
    )
    
    return logger
