#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
China A-Share Stock Analysis Tool
A股个股技术分析工具

Usage:
    python stock_analyzer.py analyze <stock_code>    分析单只股票
    python stock_analyzer.py analyze 600519,000858   分析多只股票
    python stock_analyzer.py quote <stock_code>      获取股票报价
    python stock_analyzer.py market                  获取大盘概览
"""

import sys
import os
import json
from typing import Optional, Dict
from datetime import datetime
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
from utils import (
    get_stock_zh_a_spot_em,
    get_stock_zh_a_hist,
    get_market_overview,
    calculate_ma,
    calculate_rsi,
    calculate_macd,
    calculate_bollinger_bands,
    calculate_volume_analysis,
    calculate_atr,
    calculate_price_change,
    create_stock_analysis_report,
    format_market_overview,
    DataFetchError
)
from config.settings import config, format_stock_code


class StockAnalyzer:
    """股票分析器"""
    
    def __init__(self):
        self.config = config
    
    def fetch_stock_info(self, stock_code: str) -> Optional[Dict]:
        """获取股票基本信息"""
        try:
            df = get_stock_zh_a_spot_em()
            code = str(stock_code).strip()
            
            stock_row = df[df['代码'] == code]
            if stock_row.empty:
                return None
            
            row = stock_row.iloc[0]
            return {
                'code': code,
                'name': row['名称'],
                'price': float(row['最新价']) if pd.notna(row['最新价']) else None,
                'change_pct': float(row['涨跌幅']) if pd.notna(row['涨跌幅']) else None,
                'change_amount': float(row['涨跌额']) if pd.notna(row['涨跌额']) else None,
                'volume': float(row['成交量']) if pd.notna(row['成交量']) else None,
                'amount': float(row['成交额']) if pd.notna(row['成交额']) else None,
                'high': float(row['最高']) if pd.notna(row['最高']) else None,
                'low': float(row['最低']) if pd.notna(row['最低']) else None,
                'open': float(row['开盘']) if pd.notna(row['开盘']) else None,
                'prev_close': float(row['昨收']) if pd.notna(row['昨收']) else None,
                'pe_ttm': float(row['市盈率-动态']) if pd.notna(row['市盈率-动态']) else None,
                'pb': float(row['市净率']) if pd.notna(row['市净率']) else None,
                'total_market_cap': float(row['总市值']) if pd.notna(row['总市值']) else None,
                'circulating_market_cap': float(row['流通市值']) if pd.notna(row['流通市值']) else None,
                'turnover': float(row['换手率']) if pd.notna(row['换手率']) else None,
                'amplitude': float(row['振幅']) if pd.notna(row['振幅']) else None,
            }
        except Exception as e:
            print(f"Error fetching stock info: {e}", file=sys.stderr)
            return None
    
    def fetch_historical_data(self, stock_code: str) -> Optional[pd.DataFrame]:
        """获取历史K线数据"""
        try:
            df = get_stock_zh_a_hist(
                symbol=stock_code,
                period="daily",
                adjust="qfq"
            )
            if df is None or df.empty:
                return None
            return df.tail(self.config.data.default_history_days)
        except Exception as e:
            print(f"Error fetching historical data: {e}", file=sys.stderr)
            return None
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Optional[Dict]:
        """计算技术指标"""
        if df is None or len(df) < 20:
            return None
        
        prices = df['收盘']
        volumes = df['成交量']
        
        # 均线
        ma = {
            'ma5': calculate_ma(prices, 5),
            'ma10': calculate_ma(prices, 10),
            'ma20': calculate_ma(prices, 20),
            'ma60': calculate_ma(prices, 60),
        }
        
        # RSI
        rsi = calculate_rsi(prices, self.config.data.rsi_period)
        
        # MACD
        macd = calculate_macd(
            prices,
            self.config.data.macd_params[0],
            self.config.data.macd_params[1],
            self.config.data.macd_params[2]
        )
        
        # 布林带
        bollinger = calculate_bollinger_bands(prices, self.config.data.bollinger_period)
        
        # 成交量分析
        volume = calculate_volume_analysis(volumes, self.config.data.volume_avg_period)
        
        # ATR
        atr = calculate_atr(df['最高'], df['最低'], df['收盘'], 14)
        
        # 涨跌幅统计
        price_change_5d = calculate_price_change(prices, 5)
        price_change_20d = calculate_price_change(prices, 20)
        
        return {
            'ma': ma,
            'rsi': rsi,
            'macd': macd,
            'bollinger': bollinger,
            'volume': volume,
            'atr': atr,
            'price_change_5d': price_change_5d,
            'price_change_20d': price_change_20d,
        }
    
    def analyze(self, stock_code: str) -> Optional[Dict]:
        """完整分析一只股票"""
        info = self.fetch_stock_info(stock_code)
        if not info:
            return None
        
        hist_df = self.fetch_historical_data(stock_code)
        technical = self.calculate_technical_indicators(hist_df) if hist_df is not None else None
        
        return {
            'info': info,
            'technical': technical,
            'data_date': datetime.now().strftime(self.config.output.datetime_format)
        }
    
    def analyze_multiple(self, codes: list) -> Dict:
        """分析多只股票"""
        results = []
        for code in codes:
            code = code.strip()
            if not code:
                continue
            
            print(f"\n{'='*60}")
            print(f"分析股票: {code}")
            print(f"{'='*60}\n")
            
            result = self.analyze(code)
            if result:
                print(create_stock_analysis_report(result))
                results.append(result)
            else:
                print(f"Error: Failed to analyze stock {code}")
        
        return {'results': results, 'count': len(results)}


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    command = sys.argv[1]
    analyzer = StockAnalyzer()
    
    if command == "analyze":
        if len(sys.argv) < 3:
            print("Error: Please provide stock code(s)")
            print("Example: python stock_analyzer.py analyze 600519")
            sys.exit(1)
        
        codes = sys.argv[2].split(',')
        analyzer.analyze_multiple(codes)
    
    elif command == "quote":
        if len(sys.argv) < 3:
            print("Error: Please provide stock code")
            sys.exit(1)
        
        code = sys.argv[2].strip()
        info = analyzer.fetch_stock_info(code)
        if info:
            print(f"\n股票: {info['name']} ({info['code']})")
            print(f"价格: {info['price']} 元")
            print(f"涨跌: {info['change_pct']}% ({info['change_amount']} 元)")
            print(f"最高: {info['high']} | 最低: {info['low']}")
            print(f"成交量: {info['volume']:.0f} 手")
            print(f"换手率: {info['turnover']}%")
        else:
            print(f"Error: Failed to fetch quote for {code}")
    
    elif command == "market":
        data = get_market_overview()
        print(format_market_overview(data))
    
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
