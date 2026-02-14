#!/usr/bin/env python3
"""
Excel 命令解析器
解析用户自然语言指令，转换为具体操作
"""

import re
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from loguru import logger


class ExcelCommandType(Enum):
    """Excel 命令类型"""
    UPLOAD = "upload"              # 上传文件
    SUMMARY = "summary"            # 查看摘要
    EXTRACT_COLUMN = "extract"     # 提取列
    FILTER = "filter"              # 筛选数据
    STATISTICS = "stats"           # 统计分析
    EXPORT = "export"              # 导出数据
    HELP = "help"                  # 帮助
    UNKNOWN = "unknown"            # 未知命令


@dataclass
class ExcelCommand:
    """Excel 命令对象"""
    command_type: ExcelCommandType
    column: Optional[str] = None
    condition: Optional[str] = None
    value: Optional[str] = None
    limit: int = 100
    raw_text: str = ""


class ExcelCommandParser:
    """Excel 命令解析器"""
    
    # 命令关键词映射
    COMMAND_PATTERNS = {
        ExcelCommandType.SUMMARY: [
            r'摘要|概况|信息|内容|有什么',
            r'显示.*内容|查看.*内容|文件.*内容',
        ],
        ExcelCommandType.EXTRACT_COLUMN: [
            r'提取.*列|获取.*列|导出.*列|第[\d一二三四五六七八九十]+列',
            r'列[\d一二三四五六七八九十]+|列[A-Z]+',
            r'提取(.+?)列的数据',
            r'获取(.+?)的内容',
        ],
        ExcelCommandType.FILTER: [
            r'筛选|过滤|查找.*条件|条件.*筛选',
            r'找出|查询|搜索',
        ],
        ExcelCommandType.STATISTICS: [
            r'统计|分析|计算|平均值|求和|最大|最小',
            r'统计信息|数据分析|列统计',
        ],
        ExcelCommandType.EXPORT: [
            r'导出|转换|转成json|保存为',
        ],
        ExcelCommandType.HELP: [
            r'帮助|help|怎么用|示例',
        ],
    }
    
    # 列标识提取模式
    COLUMN_PATTERNS = [
        r'第([\d一二三四五六七八九十]+)列',
        r'列[\s]*([A-Za-z\u4e00-\u9fa5]+)',
        r'["\']([^"\']+)["\']列',
        r'列["\']([^"\']+)["\']',
    ]
    
    # 条件关键词
    CONDITION_KEYWORDS = {
        '等于': ['等于', '是', '为', '==', '='],
        '大于': ['大于', '超过', '高于', '>', '大于等于', '>='],
        '小于': ['小于', '低于', '不足', '<', '小于等于', '<='],
        '包含': ['包含', '含有', '有', '包括', 'like', '匹配'],
    }
    
    def __init__(self):
        logger.info("✅ Excel 命令解析器初始化完成")
    
    def parse(self, text: str) -> ExcelCommand:
        """
        解析用户输入
        
        Args:
            text: 用户输入文本
            
        Returns:
            ExcelCommand 对象
        """
        text_lower = text.lower().strip()
        
        # 识别命令类型
        cmd_type = self._detect_command_type(text_lower)
        
        # 提取列名
        column = self._extract_column(text)
        
        # 提取条件
        condition, value = self._extract_condition(text)
        
        # 提取数量限制
        limit = self._extract_limit(text)
        
        return ExcelCommand(
            command_type=cmd_type,
            column=column,
            condition=condition,
            value=value,
            limit=limit,
            raw_text=text
        )
    
    def _detect_command_type(self, text: str) -> ExcelCommandType:
        """检测命令类型"""
        for cmd_type, patterns in self.COMMAND_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return cmd_type
        
        return ExcelCommandType.UNKNOWN
    
    def _extract_column(self, text: str) -> Optional[str]:
        """提取列标识"""
        # 尝试各种模式
        for pattern in self.COLUMN_PATTERNS:
            match = re.search(pattern, text)
            if match:
                column = match.group(1).strip()
                
                # 处理中文数字
                chinese_nums = {
                    '一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
                    '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
                }
                for cn, num in chinese_nums.items():
                    column = column.replace(cn, num)
                
                return column
        
        return None
    
    def _extract_condition(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """提取条件和值"""
        # 查找条件关键词
        for cond_type, keywords in self.CONDITION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    # 尝试提取值
                    # 模式: "大于 100"、"等于 '张三'"、"包含 关键词"
                    pattern = rf'{keyword}[\s]*["\']?([^"\']+)["\']?'
                    match = re.search(pattern, text)
                    if match:
                        return cond_type, match.group(1).strip()
                    
                    # 尝试下一个模式: 关键词后的数字或引号内容
                    after_pattern = rf'{keyword}[\s]+(\d+\.?\d*)'
                    match = re.search(after_pattern, text)
                    if match:
                        return cond_type, match.group(1)
        
        return None, None
    
    def _extract_limit(self, text: str) -> int:
        """提取数量限制"""
        # 匹配 "前N条"、"前N个"、"limit N" 等
        patterns = [
            r'前(\d+)[条个行]',
            r'limit[\s]*(\d+)',
            r'最多(\d+)',
            r'最多[取拿](\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 100  # 默认限制
    
    def generate_help_text(self) -> str:
        """生成帮助文本"""
        help_text = """📊 **Excel 分析助手使用指南**

📁 **1. 上传文件**
   发送 Excel 文件（直接上传文件）

📋 **2. 查看摘要**
   "查看文件摘要"
   "显示内容概况"
   "有什么内容"

📊 **3. 提取列数据**
   "提取第2列的数据"
   "获取'姓名'列的内容"
   "导出第3列"
   "提取A列"

🔍 **4. 筛选数据**
   "筛选年龄大于30的数据"
   "找出状态等于'已完成'的行"
   "查询名称包含'测试'的记录"

📈 **5. 统计分析**
   "分析金额列的统计信息"
   "计算第4列的平均值"
   "统计'数量'列"

💾 **6. 导出数据**
   "导出为JSON"
   "转换成JSON格式"

💡 **示例**:
• "提取第2列的前10条"
• "分析销售额列的统计"
• "筛选状态等于'已通过'的数据"
• "导出姓名列的内容"

**提示**: 支持列号（第N列）、列名（"姓名"）、Excel列标（A、B、C）三种方式指定列。
"""
        return help_text
    
    def format_extract_result(self, data: list, column_name: str, info: str) -> str:
        """格式化提取结果"""
        result = f"📊 **'{column_name}' 列数据提取结果**\n\n"
        result += f"{info}\n\n"
        
        if len(data) <= 20:
            result += "**数据内容**:\n"
            for i, item in enumerate(data, 1):
                result += f"{i}. {item}\n"
        else:
            result += "**数据预览** (前20条):\n"
            for i, item in enumerate(data[:20], 1):
                result += f"{i}. {item}\n"
            result += f"\n... 共 {len(data)} 条数据"
        
        return result
    
    def format_filter_result(self, df, info: str) -> str:
        """格式化筛选结果"""
        if len(df) == 0:
            return f"{info}\n\n❌ 未找到符合条件的数据"
        
        result = f"📊 **数据筛选结果**\n\n"
        result += f"{info}\n\n"
        
        # 显示前10行
        preview = df.head(10).to_string(index=False)
        result += f"**数据预览**:\n```\n{preview}\n```"
        
        if len(df) > 10:
            result += f"\n... 还有 {len(df) - 10} 行"
        
        return result


# 使用示例
if __name__ == "__main__":
    parser = ExcelCommandParser()
    
    # 测试用例
    test_cases = [
        "提取第2列的数据",
        "获取'姓名'列的前10条",
        "分析金额列的统计信息",
        "筛选状态等于'已完成'的数据",
        "导出第3列",
        "找出年龄大于30的记录",
    ]
    
    for text in test_cases:
        cmd = parser.parse(text)
        print(f"\n输入: {text}")
        print(f"  类型: {cmd.command_type.value}")
        print(f"  列: {cmd.column}")
        print(f"  条件: {cmd.condition}")
        print(f"  值: {cmd.value}")
        print(f"  限制: {cmd.limit}")
