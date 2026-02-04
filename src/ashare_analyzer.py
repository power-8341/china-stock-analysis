#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股智能分析系统 - 涨停股分析
功能：涨停股分析 + 自选股名称智能匹配
"""

import sys
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
from utils import (
    get_stock_zt_pool_em,
    get_stock_info_a_code_name,
    get_stock_zh_a_daily,
    get_stock_individual_info_em,
    format_amount,
    simplify_zt_reason
)
from config.settings import config, get_exchange_prefix


class AShareAnalyzer:
    """A股智能分析系统"""
    
    def __init__(self, date_str: str = None):
        self.date_str = date_str or datetime.now().strftime(config.output.date_format)
        self.date_fmt = self.date_str.replace('-', '')
        self.config = config
    
    def get_zt_data(self) -> pd.DataFrame:
        """采集涨停股核心数据"""
        print(f"📊 采集{self.date_str}涨停股数据...")
        
        try:
            df = get_stock_zt_pool_em()
            if df.empty:
                return pd.DataFrame()
            
            result = []
            for _, row in df.iterrows():
                result.append({
                    '名称': row.get('名称', ''),
                    '最新价': round(float(row.get('最新价', 0)), 2),
                    '涨跌幅': round(float(row.get('涨跌幅', 0)), 2),
                    '封单金额': format_amount(row.get('封单资金', 0)),
                    '连板数': int(row.get('连板数', 1)),
                    '换手率': round(float(row.get('换手率', 0)), 2),
                    '成交额': format_amount(row.get('成交额', 0)),
                    '主力净流入': format_amount(row.get('主力净流入', 0)),
                    '核心概念': str(row.get('所属行业', '其他'))[:8],
                    '涨停原因': simplify_zt_reason(row.get('涨停原因', ''))
                })
            
            return pd.DataFrame(result)
        except Exception as e:
            print(f"❌ 涨停数据采集失败: {e}")
            return pd.DataFrame()
    
    def get_watchlist_data(self, names: List[str]) -> pd.DataFrame:
        """自选股名称智能匹配采集"""
        print(f"🔍 智能匹配自选股: {', '.join(names)}")
        
        try:
            stock_df = get_stock_info_a_code_name()
            name_to_code = dict(zip(stock_df['name'], stock_df['code']))
        except:
            name_to_code = {}
        
        result = []
        for name in names:
            code = name_to_code.get(name, '')
            if not code:
                result.append(self._create_empty_record(name, '未匹配'))
                continue
            
            try:
                prefix = get_exchange_prefix(code)
                df = get_stock_zh_a_daily(symbol=f"{prefix}{code}", adjust='qfq')
                
                if len(df) < 5:
                    result.append(self._create_empty_record(name, code))
                    continue
                
                latest = df.iloc[-1]
                prev = df.iloc[-2] if len(df) > 1 else latest
                
                # 计算5日均量
                vol_5d = df['volume'].tail(5).mean()
                vol_today = latest['volume']
                vol_abnormal = "量能异动" if vol_today > vol_5d * 1.5 else "无量能异动"
                
                # 获取行业概念
                try:
                    info = get_stock_individual_info_em(symbol=code)
                    industry = info[info['item'] == '行业']['value'].values[0] if len(info) > 0 else '其他'
                    industry = industry[:8]
                except:
                    industry = '其他'
                
                change = round((latest['close'] / prev['close'] - 1) * 100, 2)
                
                result.append({
                    '名称': name,
                    '代码': code,
                    '最新价': round(latest['close'], 2),
                    '涨跌幅': change,
                    '成交额': format_amount(latest['volume'] * latest['close']),
                    '换手率': round(float(latest['volume']) / 10000, 2),
                    '主力净流入': '计算中...',
                    '核心概念': industry,
                    '5日均量': format_amount(vol_5d * latest['close']),
                    '量能异动': vol_abnormal
                })
            except Exception as e:
                result.append(self._create_empty_record(name, code, '获取失败'))
        
        return pd.DataFrame(result)
    
    def _create_empty_record(self, name: str, code: str, price: str = '-') -> Dict:
        """创建空记录"""
        return {
            '名称': name,
            '代码': code,
            '最新价': price,
            '涨跌幅': '-',
            '成交额': '-',
            '换手率': '-',
            '主力净流入': '-',
            '核心概念': '-',
            '5日均量': '-',
            '量能异动': '-'
        }
    
    def analyze_zt_tier(self, df: pd.DataFrame) -> pd.DataFrame:
        """涨停天梯榜（按连板数排序）"""
        if df.empty:
            return pd.DataFrame()
        
        df_sorted = df.sort_values(['连板数', '封单金额'], ascending=[False, False])
        return df_sorted[['名称', '连板数', '封单金额', '核心概念']].head(15)
    
    def analyze_concept_distribution(self, df: pd.DataFrame) -> pd.DataFrame:
        """涨停股概念分布TOP5"""
        if df.empty:
            return pd.DataFrame()
        
        concept_counts = df['核心概念'].value_counts().head(5)
        return pd.DataFrame({
            '概念': concept_counts.index,
            '涨停家数': concept_counts.values
        })
    
    def generate_report(self, watchlist_names: List[str] = None) -> str:
        """生成完整分析报告"""
        if watchlist_names is None:
            watchlist_names = self.config.watchlist.default_stocks
        
        zt_df = self.get_zt_data()
        watch_df = self.get_watchlist_data(watchlist_names)
        
        report = [f"# 📊 A股智能分析报告 ({self.date_str})", "\n---\n"]
        
        # 1. 涨停股核心数据表
        if not zt_df.empty:
            report.append("## 一、涨停股核心数据\n")
            report.append(zt_df.to_markdown(index=False))
            report.append("\n")
        
        # 2. 自选股核心数据表
        if not watch_df.empty:
            report.append("## 二、自选股核心数据（名称智能匹配）\n")
            report.append(watch_df.to_markdown(index=False))
            report.append("\n")
        
        # 3. 涨停天梯榜
        if not zt_df.empty:
            tier_df = self.analyze_zt_tier(zt_df)
            report.append("## 三、涨停天梯榜\n")
            report.append("**排序规则**：连板数→封单金额\n")
            report.append(tier_df.to_markdown(index=False))
            report.append("\n")
        
        # 4. 概念分布
        if not zt_df.empty:
            concept_df = self.analyze_concept_distribution(zt_df)
            report.append("## 四、涨停股概念分布TOP5\n")
            report.append(concept_df.to_markdown(index=False))
            report.append("\n")
        
        # 5. 自选股分析卡片
        if not watch_df.empty:
            report.append("## 五、自选股分析卡片\n")
            report.append(self._generate_watchlist_cards(watch_df))
        
        return '\n'.join(report)
    
    def _generate_watchlist_cards(self, df: pd.DataFrame) -> str:
        """生成自选股分析卡片"""
        cards = []
        for _, row in df.iterrows():
            card = f"""### 📋 {row['名称']}
| 维度 | 数据 | 解读 |
|------|------|------|
| **当日表现** | 收{row['最新价']} ({row['涨跌幅']}%) | 成交{row['成交额']}，{row['量能异动']} |
| **核心概念** | {row['核心概念']} | 概念热度关联涨停股分析 |
| **资金行为** | {row['主力净流入']} | {'主力净流入' if row['主力净流入'] != '-' and '亿' in str(row['主力净流入']) else '主力净流出'} |
"""
            cards.append(card)
        return '\n'.join(cards)
    
    def save_report(self, report: str, filename: str = None):
        """保存报告到文件"""
        if filename is None:
            filename = f"ashare_analysis_{self.date_fmt}.md"
        
        os.makedirs(self.config.output.report_dir, exist_ok=True)
        filepath = os.path.join(self.config.output.report_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return filepath


def main():
    """主函数"""
    # 解析命令行参数
    date_str = sys.argv[1] if len(sys.argv) > 1 else None
    
    analyzer = AShareAnalyzer(date_str)
    
    # 生成报告
    report = analyzer.generate_report()
    print(report)
    
    # 保存报告
    filepath = analyzer.save_report(report)
    print(f"\n✅ 报告已保存: {filepath}")


if __name__ == "__main__":
    main()
