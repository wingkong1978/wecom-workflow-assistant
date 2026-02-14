#!/usr/bin/env python3
"""
Excel 文件分析模块
支持上传、解析、字段提取
"""

import pandas as pd
import openpyxl
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import json
from datetime import datetime
from loguru import logger


class ExcelAnalyzer:
    """Excel 文件分析器"""
    
    def __init__(self, temp_dir: str = "/tmp/excel_uploads"):
        """
        初始化 Excel 分析器
        
        Args:
            temp_dir: 临时文件存储目录
        """
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(exist_ok=True)
        self.current_file: Optional[Path] = None
        self.current_df: Optional[pd.DataFrame] = None
        self.file_info: Dict[str, Any] = {}
        
        logger.info(f"✅ Excel 分析器初始化完成 (临时目录: {temp_dir})")
    
    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        保存上传的文件
        
        Args:
            file_content: 文件二进制内容
            filename: 原始文件名
            
        Returns:
            保存后的文件路径
        """
        try:
            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_filename = f"{timestamp}_{filename}"
            file_path = self.temp_dir / safe_filename
            
            # 保存文件
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            self.current_file = file_path
            logger.info(f"✅ 文件保存成功: {file_path}")
            
            # 加载文件
            self._load_file(file_path)
            
            return str(file_path)
        
        except Exception as e:
            logger.error(f"❌ 保存文件失败: {e}")
            raise
    
    def _load_file(self, file_path) -> None:
        """
        加载 Excel 文件
        
        Args:
            file_path: 文件路径 (str 或 Path)
        """
        try:
            # 确保是 Path 对象
            if isinstance(file_path, str):
                file_path = Path(file_path)
            
            # 读取 Excel
            self.current_df = pd.read_excel(file_path, engine='openpyxl')
            
            # 获取文件信息
            wb = openpyxl.load_workbook(file_path, read_only=True)
            sheet_names = wb.sheetnames
            wb.close()
            
            self.file_info = {
                "filename": file_path.name,
                "sheet_names": sheet_names,
                "row_count": len(self.current_df),
                "column_count": len(self.current_df.columns),
                "columns": list(self.current_df.columns),
                "file_size": file_path.stat().st_size,
            }
            
            logger.info(f"✅ 文件加载成功: {self.file_info['row_count']} 行, {self.file_info['column_count']} 列")
        
        except Exception as e:
            logger.error(f"❌ 加载文件失败: {e}")
            raise
    
    def get_file_summary(self) -> str:
        """
        获取文件摘要信息
        
        Returns:
            格式化的摘要文本
        """
        if self.current_df is None:
            return "❌ 请先上传 Excel 文件"
        
        summary = f"""📊 **Excel 文件摘要**

📁 **文件名**: {self.file_info['filename']}
📄 **工作表**: {', '.join(self.file_info['sheet_names'])}
📏 **数据规模**: {self.file_info['row_count']} 行 × {self.file_info['column_count']} 列
💾 **文件大小**: {self.file_info['file_size'] / 1024:.1f} KB

**列名列表**:
"""
        for i, col in enumerate(self.file_info['columns'], 1):
            summary += f"{i}. {col}\n"
        
        # 显示前5行预览
        summary += "\n**数据预览** (前5行):\n"
        preview = self.current_df.head().to_string(index=False)
        summary += f"```\n{preview}\n```"
        
        return summary
    
    def extract_column(self, column_identifier: str, limit: int = 100) -> Tuple[List[Any], str]:
        """
        提取指定列的数据
        
        Args:
            column_identifier: 列标识（列名、列号如"第2列"、A/B/C等）
            limit: 返回最大行数
            
        Returns:
            (数据列表, 状态信息)
        """
        if self.current_df is None:
            return [], "❌ 请先上传 Excel 文件"
        
        try:
            column_name = self._resolve_column(column_identifier)
            
            if column_name not in self.current_df.columns:
                available = ', '.join(self.file_info['columns'][:10])
                return [], f"❌ 列 '{column_identifier}' 不存在\n可用列: {available}..."
            
            # 提取数据
            data = self.current_df[column_name].head(limit).tolist()
            
            # 统计信息
            non_null_count = self.current_df[column_name].notna().sum()
            null_count = self.current_df[column_name].isna().sum()
            
            info = f"✅ 成功提取列 '{column_name}'\n"
            info += f"📊 数据量: {len(data)} 条 (非空: {non_null_count}, 空值: {null_count})\n"
            info += f"📋 数据类型: {self.current_df[column_name].dtype}"
            
            return data, info
        
        except Exception as e:
            logger.error(f"❌ 提取列失败: {e}")
            return [], f"❌ 提取失败: {str(e)}"
    
    def _resolve_column(self, identifier: str) -> str:
        """
        解析列标识符
        
        支持格式:
        - 列名: "姓名", "金额"
        - 列号: "第2列", "第3列"
        - Excel列标: "A", "B", "C"
        
        Args:
            identifier: 列标识符
            
        Returns:
            实际列名
        """
        # 直接匹配列名
        if identifier in self.current_df.columns:
            return identifier
        
        # 处理 "第N列" 格式
        if identifier.startswith('第') and ('列' in identifier or '栏' in identifier):
            try:
                # 提取数字
                num_str = ''.join(filter(str.isdigit, identifier))
                if num_str:
                    col_idx = int(num_str) - 1  # 转换为0-based索引
                    if 0 <= col_idx < len(self.current_df.columns):
                        return self.current_df.columns[col_idx]
            except:
                pass
        
        # 处理 Excel 列标 (A, B, C...)
        if len(identifier) <= 3 and identifier.isalpha():
            try:
                # A=1, B=2, ... Z=26, AA=27
                col_num = 0
                for char in identifier.upper():
                    col_num = col_num * 26 + (ord(char) - ord('A') + 1)
                
                col_idx = col_num - 1  # 转换为0-based
                if 0 <= col_idx < len(self.current_df.columns):
                    return self.current_df.columns[col_idx]
            except:
                pass
        
        # 模糊匹配
        identifier_lower = identifier.lower()
        for col in self.current_df.columns:
            if identifier_lower in str(col).lower():
                return col
        
        return identifier  # 原样返回，让调用方处理错误
    
    def extract_by_condition(self, column: str, condition: str, value: str) -> Tuple[pd.DataFrame, str]:
        """
        按条件筛选数据
        
        Args:
            column: 列名
            condition: 条件 (等于、大于、小于、包含)
            value: 比较值
            
        Returns:
            (筛选后的DataFrame, 状态信息)
        """
        if self.current_df is None:
            return pd.DataFrame(), "❌ 请先上传 Excel 文件"
        
        try:
            col_name = self._resolve_column(column)
            
            # 条件映射
            if condition in ['等于', '==', '=']:
                result = self.current_df[self.current_df[col_name].astype(str) == value]
            elif condition in ['大于', '>']:
                result = self.current_df[self.current_df[col_name] > float(value)]
            elif condition in ['小于', '<']:
                result = self.current_df[self.current_df[col_name] < float(value)]
            elif condition in ['包含', 'contains', 'like']:
                result = self.current_df[self.current_df[col_name].astype(str).str.contains(value, na=False)]
            else:
                return pd.DataFrame(), f"❌ 不支持的条件: {condition}"
            
            info = f"✅ 筛选完成\n📊 符合条件: {len(result)} 条 / 总计 {len(self.current_df)} 条"
            return result, info
        
        except Exception as e:
            logger.error(f"❌ 条件筛选失败: {e}")
            return pd.DataFrame(), f"❌ 筛选失败: {str(e)}"
    
    def generate_statistics(self, column: str) -> str:
        """
        生成列统计信息
        
        Args:
            column: 列名
            
        Returns:
            统计报告文本
        """
        if self.current_df is None:
            return "❌ 请先上传 Excel 文件"
        
        try:
            col_name = self._resolve_column(column)
            series = self.current_df[col_name]
            
            report = f"📊 **'{col_name}' 列统计分析**\n\n"
            report += f"📏 数据量: {len(series)}\n"
            report += f"✅ 非空值: {series.notna().sum()}\n"
            report += f"❌ 空值: {series.isna().sum()}\n"
            report += f"🔤 数据类型: {series.dtype}\n"
            
            # 数值型统计
            if pd.api.types.is_numeric_dtype(series):
                report += f"\n📈 **数值统计**:\n"
                report += f"  最小值: {series.min()}\n"
                report += f"  最大值: {series.max()}\n"
                report += f"  平均值: {series.mean():.2f}\n"
                report += f"  中位数: {series.median():.2f}\n"
                report += f"  求和: {series.sum():.2f}\n"
            
            # 类别型统计
            elif pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(series):
                unique_count = series.nunique()
                report += f"\n🔤 **文本统计**:\n"
                report += f"  唯一值: {unique_count}\n"
                
                if unique_count <= 20:
                    report += f"  值分布:\n"
                    value_counts = series.value_counts().head(10)
                    for val, count in value_counts.items():
                        report += f"    - {val}: {count} 次\n"
            
            return report
        
        except Exception as e:
            logger.error(f"❌ 统计分析失败: {e}")
            return f"❌ 分析失败: {str(e)}"
    
    def export_to_json(self, output_path: Optional[str] = None) -> str:
        """
        导出数据为 JSON
        
        Args:
            output_path: 输出路径，默认为自动生成
            
        Returns:
            输出文件路径
        """
        if self.current_df is None:
            raise ValueError("请先上传 Excel 文件")
        
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.temp_dir / f"export_{timestamp}.json"
        
        # 转换为 JSON
        json_data = self.current_df.to_json(orient='records', force_ascii=False, indent=2)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(json_data)
        
        logger.info(f"✅ 导出 JSON 成功: {output_path}")
        return str(output_path)
    
    def close(self):
        """清理资源"""
        self.current_df = None
        self.current_file = None
        self.file_info = {}
        logger.info("✅ Excel 分析器已关闭")


# 单例模式
_excel_analyzer: Optional[ExcelAnalyzer] = None

def get_excel_analyzer() -> ExcelAnalyzer:
    """获取 Excel 分析器实例（单例）"""
    global _excel_analyzer
    if _excel_analyzer is None:
        _excel_analyzer = ExcelAnalyzer()
    return _excel_analyzer
