# A股智能分析系统 - 配置文件
"""
配置文件 - 统一管理所有参数
"""

import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class DataConfig:
    """数据配置"""
    # 默认分析天数
    default_history_days: int = 60
    # RSI周期
    rsi_period: int = 14
    # MACD参数 (快线, 慢线, 信号线)
    macd_params: tuple = (12, 26, 9)
    # 布林带周期
    bollinger_period: int = 20
    # KDJ参数
    kdj_period: int = 9
    # 均线周期
    ma_periods: List[int] = field(default_factory=lambda: [5, 10, 20, 60])
    # 成交量均值周期
    volume_avg_period: int = 20


@dataclass
class ThresholdConfig:
    """阈值配置"""
    # RSI超买/超卖阈值
    rsi_overbought: float = 70.0
    rsi_oversold: float = 30.0
    # 量比阈值
    volume_ratio_high: float = 1.5
    volume_ratio_extreme: float = 2.0
    # 涨跌停阈值
    limit_up_pct: float = 9.9
    limit_down_pct: float = -9.9
    # 布林带位置阈值
    bollinger_lower_threshold: float = 10.0
    bollinger_upper_threshold: float = 90.0


@dataclass
class OutputConfig:
    """输出配置"""
    # 报告保存路径
    report_dir: str = "/tmp/stock_reports"
    # 日期格式
    date_format: str = "%Y-%m-%d"
    # 时间戳格式
    datetime_format: str = "%Y-%m-%d %H:%M:%S"
    # 文件命名格式
    filename_date_format: str = "%Y%m%d"


@dataclass
class WatchlistConfig:
    """自选股配置"""
    # 默认自选股
    default_stocks: List[str] = field(default_factory=lambda: [
        '浙文互联', '东阳光', '烽火通信', '贵州茅台', '比亚迪'
    ])
    # 选股默认监控列表
    picker_watchlist: List[str] = field(default_factory=lambda: [
        '600498', '600519', '000858', '600986', '300750',
        '000333', '002594', '300014', '600036', '000002'
    ])


@dataclass
class AppConfig:
    """应用配置"""
    # 应用名称
    app_name: str = "A股智能分析系统"
    # 版本号
    version: str = "1.0.0"
    # 数据配置
    data: DataConfig = field(default_factory=DataConfig)
    # 阈值配置
    threshold: ThresholdConfig = field(default_factory=ThresholdConfig)
    # 输出配置
    output: OutputConfig = field(default_factory=OutputConfig)
    # 自选股配置
    watchlist: WatchlistConfig = field(default_factory=WatchlistConfig)


# 全局配置实例
config = AppConfig()


def get_exchange_prefix(stock_code: str) -> str:
    """根据股票代码判断交易所前缀"""
    code = str(stock_code).strip()
    if code.startswith(('600', '601', '603', '605', '688')):
        return 'sh'  # 上海
    elif code.startswith(('000', '001', '002', '003', '300', '301')):
        return 'sz'  # 深圳
    return 'sh'  # 默认上海


def format_stock_code(stock_code: str) -> str:
    """格式化股票代码，添加交易所前缀"""
    prefix = get_exchange_prefix(stock_code)
    return f"{prefix}{stock_code}"
