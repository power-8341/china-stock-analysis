#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股选股插件 - 多因子选股系统
策略：一进二、龙虎榜、技术指标（RSI/布林带/KDJ）
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional

sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import numpy as np
from utils import (
    get_stock_zt_pool_previous_em,
    get_stock_lhb_detail_em,
    get_stock_zh_a_daily,
    get_exchange_prefix,
    format_amount
)
from config.settings import config


class StockPickerPlugin:
    """A股选股插件 - 多因子选股系统"""
    
    VERSION = "1.0.0"
    PLUGIN_NAME = "A股选股插件"
    
    def __init__(self):
        self.config = config
        self.results = {
            'timestamp': datetime.now().strftime(self.config.output.datetime_format),
            'plugin': self.PLUGIN_NAME,
            'version': self.VERSION,
            'strategies': {}
        }
    
    def strategy_yijiner(self, top_n: int = 20) -> List[Dict]:
        """
        一进二策略：首板涨停后，次日冲击二板
        """
        print("🔍 执行【一进二】选股策略...")
        
        try:
            yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
            zt_yesterday = get_stock_zt_pool_previous_em(date=yesterday)
            
            if zt_yesterday.empty:
                print("  ⚠️ 未获取到昨日涨停数据")
                return []
            
            picks = []
            for _, row in zt_yesterday.head(top_n).iterrows():
                picks.append({
                    'code': row.get('代码', ''),
                    'name': row.get('名称', ''),
                    'yesterday_close': row.get('收盘价', ''),
                    'limit_price': row.get('涨停价', ''),
                    'reason': '昨日首板涨停，关注一进二机会'
                })
            
            self.results['strategies']['一进二'] = picks
            print(f"  ✅ 选出 {len(picks)} 只股票")
            return picks
            
        except Exception as e:
            print(f"  ❌ 一进二策略失败: {e}")
            return []
    
    def strategy_longhubang(self, top_n: int = 10) -> List[Dict]:
        """
        龙虎榜策略：跟随主力资金
        """
        print("🔍 执行【龙虎榜】选股策略...")
        
        try:
            df = get_stock_lhb_detail_em()
            
            if df.empty:
                print("  ⚠️ 未获取到龙虎榜数据")
                return []
            
            picks = []
            for _, row in df.head(top_n).iterrows():
                code = row.get('代码', '')
                name = row.get('名称', '')
                change = row.get('涨跌幅', '')
                interpretation = row.get('解读', '')
                
                if '机构' in str(interpretation) or '买入' in str(interpretation):
                    picks.append({
                        'code': code,
                        'name': name,
                        'change': change,
                        'interpretation': interpretation,
                        'reason': '龙虎榜机构/游资买入，跟随主力'
                    })
            
            self.results['strategies']['龙虎榜'] = picks
            print(f"  ✅ 选出 {len(picks)} 只股票")
            return picks
            
        except Exception as e:
            print(f"  ❌ 龙虎榜策略失败: {e}")
            return []
    
    def calculate_indicators(self, code: str) -> Optional[Dict]:
        """计算个股技术指标"""
        try:
            prefix = get_exchange_prefix(code)
            df = get_stock_zh_a_daily(symbol=f"{prefix}{code}", adjust="qfq")
            
            if len(df) < 30:
                return None
            
            # 计算RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            # 计算布林带
            df['ma20'] = df['close'].rolling(window=20).mean()
            df['std20'] = df['close'].rolling(window=20).std()
            df['boll_upper'] = df['ma20'] + 2 * df['std20']
            df['boll_lower'] = df['ma20'] - 2 * df['std20']
            
            # 计算KDJ
            low_min = df['low'].rolling(window=9).min()
            high_max = df['high'].rolling(window=9).max()
            rsv = (df['close'] - low_min) / (high_max - low_min) * 100
            k = rsv.ewm(com=2).mean()
            d = k.ewm(com=2).mean()
            j = 3 * k - 2 * d
            
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            return {
                'close': latest['close'],
                'change': round((latest['close'] / prev['close'] - 1) * 100, 2),
                'rsi': round(rsi.iloc[-1], 2),
                'boll_upper': round(latest['boll_upper'], 2),
                'boll_lower': round(latest['boll_lower'], 2),
                'boll_percent': round((latest['close'] - latest['boll_lower']) / 
                                     (latest['boll_upper'] - latest['boll_lower']) * 100, 2),
                'k': round(k.iloc[-1], 2),
                'd': round(d.iloc[-1], 2),
                'j': round(j.iloc[-1], 2),
                'volume_ratio': round(latest['volume'] / df['volume'].tail(5).mean(), 2)
            }
        except Exception as e:
            return None
    
    def strategy_technical(self, watch_list: List[str] = None) -> List[Dict]:
        """
        技术指标策略：多因子筛选
        """
        print("🔍 执行【技术指标】选股策略...")
        
        if watch_list is None:
            watch_list = self.config.watchlist.picker_watchlist
        
        picks = []
        for code in watch_list:
            print(f"  分析 {code}...", end=' ')
            indicators = self.calculate_indicators(code)
            
            if not indicators:
                print("❌")
                continue
            
            signals = []
            
            # RSI信号
            if indicators['rsi'] < self.config.threshold.rsi_oversold:
                signals.append(f"RSI超卖({indicators['rsi']})")
            elif indicators['rsi'] > self.config.threshold.rsi_overbought:
                signals.append(f"RSI强势({indicators['rsi']})")
            
            # 布林带信号
            if indicators['boll_percent'] < self.config.threshold.bollinger_lower_threshold:
                signals.append(f"触及布林带下轨")
            elif indicators['boll_percent'] > self.config.threshold.bollinger_upper_threshold:
                signals.append(f"突破布林带上轨")
            
            # KDJ信号
            if indicators['j'] < 20:
                signals.append(f"KDJ低位(J={indicators['j']})")
            elif indicators['j'] > 80:
                signals.append(f"KDJ高位(J={indicators['j']})")
            
            # 成交量信号
            if indicators['volume_ratio'] > self.config.threshold.volume_ratio_extreme:
                signals.append(f"放量({indicators['volume_ratio']}倍)")
            
            if signals:
                picks.append({
                    'code': code,
                    'indicators': indicators,
                    'signals': signals,
                    'reason': '、'.join(signals)
                })
                print(f"✅ {' | '.join(signals)}")
            else:
                print("➡️")
        
        self.results['strategies']['技术指标'] = picks
        print(f"  ✅ 选出 {len(picks)} 只股票")
        return picks
    
    def run_all_strategies(self, watch_list: List[str] = None):
        """运行所有选股策略"""
        print("\n" + "="*60)
        print(f"📊 {self.PLUGIN_NAME} v{self.VERSION}")
        print(f"⏰ 运行时间: {self.results['timestamp']}")
        print("="*60 + "\n")
        
        self.strategy_yijiner()
        self.strategy_longhubang()
        self.strategy_technical(watch_list)
        
        return self.results
    
    def generate_report(self) -> str:
        """生成选股报告"""
        lines = [
            "="*60,
            f"📊 A股选股插件分析报告",
            f"🕐 生成时间: {self.results['timestamp']}",
            f"🔌 插件版本: {self.PLUGIN_NAME} v{self.VERSION}",
            "="*60,
            ""
        ]
        
        for strategy_name, picks in self.results['strategies'].items():
            lines.append(f"\n【{strategy_name}】选出 {len(picks)} 只:")
            lines.append("-"*60)
            
            for i, pick in enumerate(picks, 1):
                if 'indicators' in pick:
                    ind = pick['indicators']
                    lines.append(f"\n{i}. {pick['code']}")
                    lines.append(f"   💰 价格: {ind['close']} ({ind['change']:+}%)")
                    lines.append(f"   📊 RSI: {ind['rsi']} | KDJ J: {ind['j']}")
                    lines.append(f"   📈 布林带: {ind['boll_percent']:.1f}%")
                    lines.append(f"   📊 成交量: {ind['volume_ratio']}倍")
                    lines.append(f"   🎯 信号: {pick['reason']}")
                else:
                    lines.append(f"\n{i}. {pick['code']} {pick.get('name', '')}")
                    if 'change' in pick:
                        lines.append(f"   📈 涨跌幅: {pick['change']}%")
                    if 'interpretation' in pick:
                        lines.append(f"   📋 {pick['interpretation']}")
                    lines.append(f"   🎯 {pick['reason']}")
        
        lines.append("\n" + "="*60)
        lines.append("⚠️ 免责声明：本插件仅供学习研究，不构成投资建议")
        lines.append("="*60)
        
        return "\n".join(lines)
    
    def save_results(self) -> tuple:
        """保存结果到文件"""
        os.makedirs(self.config.output.report_dir, exist_ok=True)
        date_str = datetime.now().strftime(self.config.output.filename_date_format)
        
        # JSON格式
        json_file = os.path.join(self.config.output.report_dir, f'stock_picker_{date_str}.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        
        # 文本报告
        report = self.generate_report()
        txt_file = os.path.join(self.config.output.report_dir, f'stock_picker_report_{date_str}.txt')
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return json_file, txt_file


def main():
    """主函数"""
    picker = StockPickerPlugin()
    
    # 运行所有策略
    picker.run_all_strategies()
    
    # 生成报告
    report = picker.generate_report()
    print("\n" + report)
    
    # 保存结果
    json_file, txt_file = picker.save_results()
    print(f"\n✅ 结果已保存:")
    print(f"  JSON: {json_file}")
    print(f"  报告: {txt_file}")
    
    return picker.results


if __name__ == "__main__":
    main()
