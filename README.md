# A股智能分析系统

基于 AKShare 的 A股量化分析工具集，支持涨停股分析、技术指标计算、智能选股等功能。

## 功能特性

- 📈 **涨停股分析** - 实时监控涨停股票，分析封单金额、连板数、涨停原因
- 📊 **技术指标** - MA、RSI、MACD、布林带、KDJ、成交量分析
- 🎯 **智能选股** - 一进二、龙虎榜、技术指标多因子选股
- 🔍 **自选股监控** - 名称智能匹配，自动获取核心数据
- 🔔 **预警系统** - 价格/涨跌幅/技术指标异常预警
- 📝 **分析报告** - Markdown/JSON 多格式输出

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 分析单只股票

```bash
python src/stock_analyzer.py analyze 600519
```

### 分析涨停股

```bash
python src/ashare_analyzer.py
```

### 运行选股插件

```bash
python src/stock_picker.py
```

### 获取大盘概览

```bash
python src/stock_analyzer.py market
```

## 项目结构

```
china-stock-analysis/
├── src/                    # 源代码
│   ├── stock_analyzer.py   # 个股技术分析
│   ├── ashare_analyzer.py  # 涨停股分析
│   ├── stock_picker.py     # 选股插件
│   ├── utils/              # 工具模块
│   │   ├── __init__.py
│   │   ├── data_fetcher.py # 数据获取
│   │   ├── indicators.py   # 技术指标计算
│   │   └── formatters.py   # 输出格式化
│   └── __init__.py
├── config/                 # 配置文件
│   └── settings.py
├── tests/                  # 测试代码
├── requirements.txt        # 依赖列表
├── README.md              # 项目文档
└── .gitignore            # Git忽略配置
```

## 技术指标说明

### 移动平均线 (MA)
- **MA5/MA10** - 短期趋势
- **MA20** - 中期趋势
- **MA60** - 中长期趋势

### RSI (相对强弱指数)
- **RSI > 70** - 超买，可能回调
- **RSI < 30** - 超卖，可能反弹

### MACD (指数平滑异同平均线)
- **金叉** - DIF上穿DEA，买入信号
- **死叉** - DIF下穿DEA，卖出信号

### 布林带 (Bollinger Bands)
- **上轨** - 压力位
- **中轨** - 20日均线
- **下轨** - 支撑位

## 选股策略

### 一进二策略
- 昨日首板涨停
- 今日关注冲击二板机会
- 适合短线交易

### 龙虎榜策略
- 跟随主力资金
- 筛选机构大额买入的股票

### 技术指标策略
- RSI 超卖/强势筛选
- 布林带触及下轨反弹机会
- KDJ 金叉信号
- 成交量放大确认

## 数据说明

- **数据源**: [AKShare](https://www.akshare.xyz/) - 开源财经数据接口
- **数据类型**: 实时行情、历史K线、财务指标
- **覆盖范围**: 沪深A股全市场
- **更新频率**: 实时(延迟约15分钟)

## 注意事项

⚠️ **风险提示**
- 本工具仅供学习研究使用
- 不构成任何投资建议
- 股市有风险，投资需谨慎
- 分析结果仅供参考，请独立判断

## 许可证

MIT License

## 更新日志

### v1.0.0 (2026-02-05)
- 🎉 初始版本发布
- 涨停股分析功能
- 技术指标计算 (MA, RSI, MACD, 布林带, KDJ)
- 多因子选股系统
- 自选股智能监控
