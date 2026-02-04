# 输出格式化工具
"""
输出格式化模块 - 统一格式化各种输出
"""

from typing import Dict, List, Any
from datetime import datetime


def format_amount(val) -> str:
    """格式化金额（极简）"""
    try:
        val = float(val)
        if val >= 1e8:
            return f"{val/1e8:.1f}亿"
        elif val >= 1e4:
            return f"{val/1e4:.0f}万"
        else:
            return f"{val:.0f}"
    except:
        return "-"


def format_price(val) -> str:
    """格式化价格"""
    try:
        return f"{float(val):.2f}"
    except:
        return "-"


def format_percent(val) -> str:
    """格式化百分比"""
    try:
        return f"{float(val):.2f}%"
    except:
        return "-"


def format_change(val) -> str:
    """格式化涨跌幅，带符号"""
    try:
        v = float(val)
        sign = "+" if v >= 0 else ""
        return f"{sign}{v:.2f}%"
    except:
        return "-"


def simplify_zt_reason(reason: str) -> str:
    """涨停原因极简（≤10字）"""
    if not reason:
        return "资金推动"
    
    # 关键词映射
    keywords = {
        '芯片': '芯片',
        '半导体': '芯片',
        'AI': 'AI',
        '人工智能': 'AI',
        '新能源': '新能源',
        '光伏': '光伏',
        '锂电池': '锂电',
        '华为': '华为链',
        '机器人': '机器人',
        '算力': '算力',
        '数据': '数据要素',
        '医药': '医药',
        '医疗': '医药',
        '消费': '消费',
        '白酒': '白酒'
    }
    
    reason_str = str(reason)
    for key, val in keywords.items():
        if key in reason_str:
            return val
    
    return reason_str[:10] if len(reason_str) > 10 else reason_str


def format_macd_trend(trend: str) -> str:
    """格式化MACD趋势描述"""
    trend_map = {
        'golden_cross': '金叉 (看涨)',
        'death_cross': '死叉 (看跌)',
        'bullish': '多头趋势',
        'bearish': '空头趋势',
        'neutral': '中性'
    }
    return trend_map.get(trend, trend)


def format_bollinger_position(position: str) -> str:
    """格式化布林带位置描述"""
    position_map = {
        'above_upper': '突破上轨',
        'below_lower': '突破下轨',
        'upper_half': '上半区',
        'lower_half': '下半区'
    }
    return position_map.get(position, position)


def format_volume_trend(trend: str) -> str:
    """格式化成交量趋势描述"""
    trend_map = {
        'extremely_high': '极度放量',
        'high': '明显放量',
        'normal': '正常',
        'low': '缩量',
        'extremely_low': '极度缩量'
    }
    return trend_map.get(trend, trend)


def format_market_overview(data: Dict) -> str:
    """格式化市场概览"""
    lines = [
        "【A股市场概览】",
        f"数据时间: {data.get('timestamp', 'N/A')}",
        ""
    ]
    
    indices = data.get('indices', {})
    for name, info in indices.items():
        lines.append(f"{name}: {info.get('price')} ({info.get('change_pct')}%)")
        lines.append(f"  最高: {info.get('high')} | 最低: {info.get('low')} | 成交额: {info.get('volume')}")
        lines.append("")
    
    stats = data.get('statistics', {})
    lines.append("涨跌统计:")
    lines.append(f"  上涨: {stats.get('up', 0)} 家")
    lines.append(f"  下跌: {stats.get('down', 0)} 家")
    lines.append(f"  平盘: {stats.get('flat', 0)} 家")
    lines.append("")
    lines.append("涨跌停统计:")
    lines.append(f"  涨停: {stats.get('limit_up', 0)} 家")
    lines.append(f"  跌停: {stats.get('limit_down', 0)} 家")
    
    return "\n".join(lines)


def create_stock_analysis_report(data: Dict) -> str:
    """创建股票分析报告"""
    if not data:
        return "Error: Unable to fetch stock data"
    
    info = data.get('info', {})
    technical = data.get('technical', {})
    
    output = [
        f"股票代码: {info.get('code', 'N/A')}",
        f"股票名称: {info.get('name', 'N/A')}",
        f"数据时间: {data.get('data_date', 'N/A')}",
        ""
    ]
    
    # 基本信息
    output.append("【基本信息】")
    output.append(f"当前价格: {format_price(info.get('price'))} 元")
    output.append(f"今日涨跌: {format_change(info.get('change_pct'))}")
    output.append(f"今日开盘: {format_price(info.get('open'))} 元")
    output.append(f"今日最高: {format_price(info.get('high'))} 元")
    output.append(f"今日最低: {format_price(info.get('low'))} 元")
    output.append(f"成交量: {info.get('volume', 0):.0f} 手")
    output.append(f"成交额: {format_amount(info.get('amount'))}")
    output.append(f"换手率: {format_percent(info.get('turnover'))}")
    output.append(f"振幅: {format_percent(info.get('amplitude'))}")
    output.append("")
    
    if technical:
        output.append("【技术指标】")
        
        # 均线
        ma = technical.get('ma', {})
        output.append(f"MA5:  {format_price(ma.get('ma5'))} 元")
        output.append(f"MA10: {format_price(ma.get('ma10'))} 元")
        output.append(f"MA20: {format_price(ma.get('ma20'))} 元")
        output.append(f"MA60: {format_price(ma.get('ma60'))} 元")
        output.append("")
        
        # RSI
        rsi = technical.get('rsi')
        if rsi is not None:
            rsi_status = "超买" if rsi > 70 else "超卖" if rsi < 30 else "中性"
            output.append(f"RSI(14): {rsi:.2f} ({rsi_status})")
        
        # MACD
        macd = technical.get('macd', {})
        output.append(f"MACD: {macd.get('macd', 0):.4f}")
        output.append(f"Signal: {macd.get('signal', 0):.4f}")
        output.append(f"Histogram: {macd.get('histogram', 0):.4f}")
        output.append(f"MACD趋势: {format_macd_trend(macd.get('trend', 'unknown'))}")
        output.append("")
        
        # 布林带
        bb = technical.get('bollinger', {})
        output.append(f"布林上轨: {format_price(bb.get('upper'))} 元")
        output.append(f"布林中轨: {format_price(bb.get('middle'))} 元")
        output.append(f"布林下轨: {format_price(bb.get('lower'))} 元")
        output.append(f"布林位置: {format_bollinger_position(bb.get('position'))}")
        output.append(f"布林带宽: {format_percent(bb.get('bandwidth'))}")
        output.append("")
        
        # 成交量
        vol = technical.get('volume', {})
        output.append(f"成交量均量(20日): {vol.get('avg_volume', 0):.0f} 手")
        output.append(f"今日成交量: {vol.get('current_volume', 0):.0f} 手")
        output.append(f"量比: {vol.get('volume_ratio', 1):.2f}x")
        output.append("")
        
        # 涨跌幅统计
        output.append(f"5日涨跌幅: {format_change(technical.get('price_change_5d', 0))}")
        output.append(f"20日涨跌幅: {format_change(technical.get('price_change_20d', 0))}")
        
        if technical.get('atr'):
            output.append(f"ATR(14): {technical.get('atr'):.2f} 元")
    
    return "\n".join(output)
