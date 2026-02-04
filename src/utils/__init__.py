# 工具模块初始化
"""
工具模块 - 包含数据获取、指标计算、格式化等功能
"""

from .data_fetcher import (
    get_stock_info_a_code_name,
    get_stock_zh_a_spot_em,
    get_stock_zh_a_hist,
    get_stock_zh_a_daily,
    get_stock_individual_info_em,
    get_stock_zt_pool_em,
    get_stock_zt_pool_previous_em,
    get_stock_lhb_detail_em,
    get_stock_zh_index_spot_sina,
    get_market_overview,
    DataFetchError
)

from .indicators import (
    calculate_ma,
    calculate_ema,
    calculate_rsi,
    calculate_macd,
    calculate_bollinger_bands,
    calculate_kdj,
    calculate_volume_analysis,
    calculate_atr,
    calculate_price_change
)

from .formatters import (
    format_amount,
    format_price,
    format_percent,
    format_change,
    simplify_zt_reason,
    format_macd_trend,
    format_bollinger_position,
    format_volume_trend,
    format_market_overview,
    create_stock_analysis_report
)

__all__ = [
    # 数据获取
    'get_stock_info_a_code_name',
    'get_stock_zh_a_spot_em',
    'get_stock_zh_a_hist',
    'get_stock_zh_a_daily',
    'get_stock_individual_info_em',
    'get_stock_zt_pool_em',
    'get_stock_zt_pool_previous_em',
    'get_stock_lhb_detail_em',
    'get_stock_zh_index_spot_sina',
    'get_market_overview',
    'DataFetchError',
    # 指标计算
    'calculate_ma',
    'calculate_ema',
    'calculate_rsi',
    'calculate_macd',
    'calculate_bollinger_bands',
    'calculate_kdj',
    'calculate_volume_analysis',
    'calculate_atr',
    'calculate_price_change',
    # 格式化
    'format_amount',
    'format_price',
    'format_percent',
    'format_change',
    'simplify_zt_reason',
    'format_macd_trend',
    'format_bollinger_position',
    'format_volume_trend',
    'format_market_overview',
    'create_stock_analysis_report'
]
