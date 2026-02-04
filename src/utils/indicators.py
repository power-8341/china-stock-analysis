# 技术指标计算工具
"""
技术指标计算模块
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Tuple


def calculate_ma(series: pd.Series, period: int) -> Optional[float]:
    """计算移动平均线"""
    if len(series) < period:
        return None
    return float(series.tail(period).mean())


def calculate_ema(series: pd.Series, period: int) -> pd.Series:
    """计算指数移动平均线"""
    return series.ewm(span=period, adjust=False).mean()


def calculate_rsi(prices: pd.Series, period: int = 14) -> Optional[float]:
    """计算RSI指标"""
    if len(prices) < period + 1:
        return None
    
    deltas = prices.diff().dropna()
    gains = deltas.where(deltas > 0, 0)
    losses = (-deltas).where(deltas < 0, 0)
    
    avg_gain = gains.tail(period).mean()
    avg_loss = losses.tail(period).mean()
    
    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0
    
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def calculate_macd(
    prices: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9
) -> Dict:
    """计算MACD指标"""
    if len(prices) < slow:
        return {'macd': None, 'signal': None, 'histogram': None, 'trend': 'unknown'}
    
    ema_fast = calculate_ema(prices, fast)
    ema_slow = calculate_ema(prices, slow)
    macd = ema_fast - ema_slow
    signal_line = calculate_ema(macd, signal)
    histogram = macd - signal_line
    
    # 判断趋势
    trend = 'neutral'
    if len(histogram) >= 2:
        if histogram.iloc[-1] > 0 and histogram.iloc[-2] < 0:
            trend = 'golden_cross'  # 金叉
        elif histogram.iloc[-1] < 0 and histogram.iloc[-2] > 0:
            trend = 'death_cross'  # 死叉
        elif histogram.iloc[-1] > 0:
            trend = 'bullish'
        else:
            trend = 'bearish'
    
    return {
        'macd': float(macd.iloc[-1]),
        'signal': float(signal_line.iloc[-1]),
        'histogram': float(histogram.iloc[-1]),
        'trend': trend
    }


def calculate_bollinger_bands(
    prices: pd.Series,
    period: int = 20,
    std_dev: int = 2
) -> Dict:
    """计算布林带"""
    if len(prices) < period:
        return {'upper': None, 'middle': None, 'lower': None, 'position': 'unknown', 'bandwidth': None}
    
    middle = prices.tail(period).mean()
    std = prices.tail(period).std()
    upper = middle + std_dev * std
    lower = middle - std_dev * std
    
    current_price = prices.iloc[-1]
    
    # 判断位置
    if current_price > upper:
        position = 'above_upper'
    elif current_price < lower:
        position = 'below_lower'
    elif current_price > middle:
        position = 'upper_half'
    else:
        position = 'lower_half'
    
    bandwidth = (upper - lower) / middle * 100 if middle > 0 else 0
    
    return {
        'upper': float(upper),
        'middle': float(middle),
        'lower': float(lower),
        'position': position,
        'bandwidth': float(bandwidth)
    }


def calculate_kdj(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 9,
    k_period: int = 3,
    d_period: int = 3
) -> Dict:
    """计算KDJ指标"""
    if len(close) < period:
        return {'k': None, 'd': None, 'j': None}
    
    low_min = low.rolling(window=period).min()
    high_max = high.rolling(window=period).max()
    rsv = (close - low_min) / (high_max - low_min) * 100
    
    k = rsv.ewm(com=k_period-1).mean()
    d = k.ewm(com=d_period-1).mean()
    j = 3 * k - 2 * d
    
    return {
        'k': float(k.iloc[-1]) if not pd.isna(k.iloc[-1]) else None,
        'd': float(d.iloc[-1]) if not pd.isna(d.iloc[-1]) else None,
        'j': float(j.iloc[-1]) if not pd.isna(j.iloc[-1]) else None
    }


def calculate_volume_analysis(volumes: pd.Series, avg_period: int = 20) -> Dict:
    """分析成交量"""
    if len(volumes) < avg_period:
        return {'avg_volume': None, 'current_volume': None, 'volume_ratio': None, 'trend': 'unknown'}
    
    avg_volume = volumes.tail(avg_period).mean()
    current_volume = volumes.iloc[-1]
    volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
    
    # 判断趋势
    if volume_ratio > 2:
        trend = 'extremely_high'
    elif volume_ratio > 1.5:
        trend = 'high'
    elif volume_ratio > 0.8:
        trend = 'normal'
    elif volume_ratio > 0.5:
        trend = 'low'
    else:
        trend = 'extremely_low'
    
    return {
        'avg_volume': float(avg_volume),
        'current_volume': float(current_volume),
        'volume_ratio': float(volume_ratio),
        'trend': trend
    }


def calculate_atr(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14
) -> Optional[float]:
    """计算ATR (Average True Range)"""
    if len(close) < period + 1:
        return None
    
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return float(tr.tail(period).mean())


def calculate_price_change(prices: pd.Series, days: int) -> Optional[float]:
    """计算N日涨跌幅"""
    if len(prices) < days + 1:
        return None
    
    current = prices.iloc[-1]
    previous = prices.iloc[-(days + 1)]
    return float((current - previous) / previous * 100)
