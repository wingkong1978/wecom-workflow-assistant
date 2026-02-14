#!/usr/bin/env python3
"""
Excel 分析处理模块
集成到企业微信机器人中
"""

from typing import Dict, Any, Optional
from loguru import logger

from core.excel_analyzer import ExcelAnalyzer, get_excel_analyzer
from core.excel_command_parser import ExcelCommandParser, ExcelCommandType


class ExcelHandler:
    """Excel 文件处理器"""
    
    def __init__(self):
        self.analyzer = get_excel_analyzer()
        self.parser = ExcelCommandParser()
        logger.info("✅ Excel 处理器初始化完成")
    
    def handle_file_upload(self, user_id: str, file_content: bytes, filename: str) -> str:
        """
        处理文件上传
        
        Args:
            user_id: 用户ID
            file_content: 文件内容
            filename: 文件名
            
        Returns:
            处理结果
        """
        try:
            # 检查文件类型
            if not filename.lower().endswith(('.xlsx', '.xls')):
                return "❌ 不支持的文件格式，请上传 Excel 文件 (.xlsx 或 .xls)"
            
            # 保存并加载文件
            file_path = self.analyzer.save_uploaded_file(file_content, filename)
            
            # 返回摘要
            summary = self.analyzer.get_file_summary()
            
            return f"✅ **文件上传成功**!\n\n{summary}\n\n💡 **提示**: 您可以发送指令分析数据，例如：\n• \"提取第2列的数据\"\n• \"分析金额列的统计\"\n• \"筛选状态等于'已完成'的行\""
        
        except Exception as e:
            logger.error(f"❌ 处理文件上传失败: {e}")
            return f"❌ 文件处理失败: {str(e)}"
    
    def handle_command(self, user_id: str, content: str) -> str:
        """
        处理 Excel 分析命令
        
        Args:
            user_id: 用户ID
            content: 用户输入
            
        Returns:
            执行结果
        """
        try:
            # 解析命令
            cmd = self.parser.parse(content)
            
            logger.info(f"📊 Excel 命令解析: {cmd.command_type.value}, 列: {cmd.column}")
            
            # 执行对应操作
            if cmd.command_type == ExcelCommandType.SUMMARY:
                return self.analyzer.get_file_summary()
            
            elif cmd.command_type == ExcelCommandType.EXTRACT_COLUMN:
                if not cmd.column:
                    return "❌ 请指定要提取的列，例如：\"提取第2列的数据\" 或 \"获取'姓名'列\""
                
                data, info = self.analyzer.extract_column(cmd.column, cmd.limit)
                return self.parser.format_extract_result(data, cmd.column, info)
            
            elif cmd.command_type == ExcelCommandType.FILTER:
                if not cmd.column or not cmd.condition:
                    return "❌ 筛选格式：\"筛选[列名][条件][值]\"，例如：\"筛选年龄大于30\""
                
                df, info = self.analyzer.extract_by_condition(cmd.column, cmd.condition, cmd.value or "")
                return self.parser.format_filter_result(df, info)
            
            elif cmd.command_type == ExcelCommandType.STATISTICS:
                if not cmd.column:
                    return "❌ 请指定要分析的列，例如：\"分析金额列的统计\""
                
                return self.analyzer.generate_statistics(cmd.column)
            
            elif cmd.command_type == ExcelCommandType.EXPORT:
                try:
                    output_path = self.analyzer.export_to_json()
                    return f"✅ **导出成功**!\n📁 文件路径: {output_path}\n\n💡 您可以直接下载该 JSON 文件"
                except Exception as e:
                    return f"❌ 导出失败: {str(e)}"
            
            elif cmd.command_type == ExcelCommandType.HELP:
                return self.parser.generate_help_text()
            
            else:
                # 未知命令，提供帮助
                return f"❓ 无法理解的指令: \"{content}\"\n\n{self.parser.generate_help_text()}"
        
        except Exception as e:
            logger.error(f"❌ 处理 Excel 命令失败: {e}")
            return f"❌ 处理失败: {str(e)}\n\n💡 发送 \"帮助\" 查看使用指南"
    
    def is_excel_command(self, content: str) -> bool:
        """
        判断是否为 Excel 相关命令
        
        Args:
            content: 用户输入
            
        Returns:
            是否是 Excel 命令
        """
        excel_keywords = [
            'excel', '表格', 'xlsx', 'xls', '提取', '列', '筛选',
            '统计', '分析', '导出', '第.*列', '数据', '文件',
        ]
        
        content_lower = content.lower()
        for keyword in excel_keywords:
            if keyword in content_lower:
                return True
        
        return False


# 单例模式
_excel_handler: Optional[ExcelHandler] = None

def get_excel_handler() -> ExcelHandler:
    """获取 Excel 处理器实例"""
    global _excel_handler
    if _excel_handler is None:
        _excel_handler = ExcelHandler()
    return _excel_handler
