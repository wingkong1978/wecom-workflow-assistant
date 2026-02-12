#!/usr/bin/env python3
"""
配置管理
"""

import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置字典
    """
    path = Path(config_path)
    
    if not path.exists():
        # 尝试其他路径
        alt_paths = [
            Path(__file__).parent.parent.parent / "config" / "config.yaml",
            Path("/source_code/wecom-workflow-assistant/config/config.yaml")
        ]
        
        for alt_path in alt_paths:
            if alt_path.exists():
                path = alt_path
                break
    
    if not path.exists():
        raise FileNotFoundError(f"配置文件未找到: {config_path}")
    
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    return config
