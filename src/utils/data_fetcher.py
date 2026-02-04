# 数据获取工具
"""
数据获取模块 - 封装 AKShare 接口
"""

import akshare as ak
import pandas as pd
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from functools import lru_cache


def get_stock_info_a_code_name() -> pd.DataFrame:
    """获取全市场股票代码-名称映射表"""
    try:
        return ak.stock_info_a_code_name()
    except Exception as e:
        raise DataFetchError(f"获取股票列表失败: {e}")


def get_stock_zh_a_spot_em() -> pd.DataFrame:
    """获取实时行情数据"""
    try:
        return ak.stock_zh_a_spot_em()
    except Exception as e:
        raise DataFetchError(f"获取实时行情失败: {e}")


def get_stock_zh_a_hist(
    symbol: str,
    period: str = "daily",
    start_date: str = None,
    end_date: str = None,
    adjust: str = "qfq"
) -> pd.DataFrame:
    """获取历史K线数据"""
    try:
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=120)).strftime('%Y%m%d')
        if end_date is None:
            end_date = datetime.now().strftime('%Y%m%d')
        
        return ak.stock_zh_a_hist(
            symbol=symbol,
            period=period,
            start_date=start_date,
            end_date=end_date,
            adjust=adjust
        )
    except Exception as e:
        raise DataFetchError(f"获取历史数据失败 ({symbol}): {e}")


def get_stock_zh_a_daily(symbol: str, adjust: str = "qfq") -> pd.DataFrame:
    """获取日线数据（旧接口）"""
    try:
        return ak.stock_zh_a_daily(symbol=symbol, adjust=adjust)
    except Exception as e:
        raise DataFetchError(f"获取日线数据失败 ({symbol}): {e}")


def get_stock_individual_info_em(symbol: str) -> pd.DataFrame:
    """获取个股基本信息"""
    try:
        return ak.stock_individual_info_em(symbol=symbol)
    except Exception as e:
        raise DataFetchError(f"获取个股信息失败 ({symbol}): {e}")


def get_stock_zt_pool_em() -> pd.DataFrame:
    """获取涨停股池数据"""
    try:
        return ak.stock_zt_pool_em()
    except Exception as e:
        raise DataFetchError(f"获取涨停股数据失败: {e}")


def get_stock_zt_pool_previous_em(date: str = None) -> pd.DataFrame:
    """获取昨日涨停股数据"""
    try:
        if date is None:
            date = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
        return ak.stock_zt_pool_previous_em(date=date)
    except Exception as e:
        raise DataFetchError(f"获取昨日涨停数据失败: {e}")


def get_stock_lhb_detail_em() -> pd.DataFrame:
    """获取龙虎榜数据"""
    try:
        return ak.stock_lhb_detail_em()
    except Exception as e:
        raise DataFetchError(f"获取龙虎榜数据失败: {e}")


def get_stock_zh_index_spot_sina() -> pd.DataFrame:
    """获取大盘指数数据"""
    try:
        return ak.stock_zh_index_spot_sina()
    except Exception as e:
        raise DataFetchError(f"获取大盘指数失败: {e}")


def get_market_overview() -> Dict:
    """获取市场概览数据"""
    result = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'indices': {},
        'statistics': {}
    }
    
    try:
        # 大盘指数
        index_df = get_stock_zh_index_spot_sina()
        
        # 上证指数
        sh_row = index_df[index_df['代码'] == 'sh000001']
        if not sh_row.empty:
            result['indices']['上证指数'] = {
                'price': sh_row.iloc[0]['最新价'],
                'change_pct': sh_row.iloc[0]['涨跌幅'],
                'high': sh_row.iloc[0]['最高'],
                'low': sh_row.iloc[0]['最低'],
                'volume': sh_row.iloc[0]['成交额']
            }
        
        # 深证成指
        sz_row = index_df[index_df['代码'] == 'sz399001']
        if not sz_row.empty:
            result['indices']['深证成指'] = {
                'price': sz_row.iloc[0]['最新价'],
                'change_pct': sz_row.iloc[0]['涨跌幅'],
                'high': sz_row.iloc[0]['最高'],
                'low': sz_row.iloc[0]['最低'],
                'volume': sz_row.iloc[0]['成交额']
            }
        
        # 创业板指
        cy_row = index_df[index_df['代码'] == 'sz399006']
        if not cy_row.empty:
            result['indices']['创业板指'] = {
                'price': cy_row.iloc[0]['最新价'],
                'change_pct': cy_row.iloc[0]['涨跌幅'],
                'high': cy_row.iloc[0]['最高'],
                'low': cy_row.iloc[0]['最低'],
                'volume': cy_row.iloc[0]['成交额']
            }
        
        # 涨跌统计
        spot_df = get_stock_zh_a_spot_em()
        result['statistics'] = {
            'up': len(spot_df[spot_df['涨跌幅'] > 0]),
            'down': len(spot_df[spot_df['涨跌幅'] < 0]),
            'flat': len(spot_df[spot_df['涨跌幅'] == 0]),
            'limit_up': len(spot_df[spot_df['涨跌幅'] >= 9.9]),
            'limit_down': len(spot_df[spot_df['涨跌幅'] <= -9.9])
        }
        
    except Exception as e:
        result['error'] = str(e)
    
    return result


class DataFetchError(Exception):
    """数据获取异常"""
    pass
