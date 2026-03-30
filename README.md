# ETF 数据自动采集系统

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![akshare](https://img.shields.io/badge/akshare-1.18.49+-green.svg)](https://github.com/akfamily/akshare)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

📊 **使用 akshare 自动采集 ETF 分钟线数据，支持定时任务和批量采集**

---

## ✨ 功能特性

### 核心功能

- ✅ **分钟线数据采集** - 支持 1/5/15/30/60 分钟数据
- ✅ **历史数据采集** - 按天存储，支持指定年月
- ✅ **定时任务** - 每天 16:30 自动采集（交易日）
- ✅ **批量采集** - 支持多个 ETF 同时采集
- ✅ **CSV 格式输出** - UTF-8-SIG 编码，Excel 兼容
- ✅ **完整日志** - 详细的采集日志和错误记录

### 支持的 ETF

| 代码 | 名称 | 交易所 | 状态 |
|------|------|--------|------|
| 159915 | 创业板 ETF | SZSE | ✅ |
| 159901 | 深证 100ETF | SZSE | ✅ |
| 510300 | 沪深 300ETF | SSE | ✅ |
| 159919 | 沪深 300ETF | SZSE | ✅ |
| 510050 | 上证 50ETF | SSE | ⚠️ |
| 588080 | 科创 50ETF | SSE | ⚠️ |
| 588000 | 科创 50ETF | SSE | ⚠️ |
| 510500 | 中证 500ETF | SSE | ⚠️ |
| 159922 | 中证 500ETF | SZSE | ⚠️ |

> ✅ = 已测试通过  ⚠️ = 数据源不支持（建议使用 Tushare）

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip3 install akshare pandas -U
```

### 2. 测试单个 ETF

```bash
# 采集 1 分钟数据
python3 etf_collector_minute.py -c 159915 -p 1

# 采集 5 分钟数据
python3 etf_collector_minute.py -c 510300 -p 5
```

### 3. 采集历史数据

```bash
# 采集 2026 年 3 月的数据
python3 etf_collector_historical.py -c 159915 -y 2026 -m 3 -p 1
```

### 4. 安装定时任务（macOS）

```bash
# 每天 16:30 自动采集 4 个核心 ETF
./install_daily_4etfs.sh
```

---

## 📖 使用说明

### 分钟线采集

```bash
# 采集所有 ETF 的 1 分钟数据
python3 etf_collector_minute.py

# 采集 5 分钟数据
python3 etf_collector_minute.py -p 5

# 采集单个 ETF
python3 etf_collector_minute.py -c 159915 -p 1

# 指定输出目录
python3 etf_collector_minute.py -o /path/to/data
```

**参数说明**：
- `-c, --code`: ETF 代码（如 159915）
- `-p, --period`: 分钟周期（1, 5, 15, 30, 60）
- `-o, --output`: 输出目录

### 历史数据采集

```bash
# 采集指定月份
python3 etf_collector_historical.py -c 159915 -y 2026 -m 3 -p 1

# 采集所有 ETF
python3 etf_collector_historical.py -c all -y 2026 -m 3
```

**参数说明**：
- `-c, --code`: ETF 代码
- `-y, --year`: 年份
- `-m, --month`: 月份
- `-p, --period`: 分钟周期

### 定时任务

```bash
# 安装定时任务（周一到周五 16:30）
./install_daily_4etfs.sh

# 手动运行
./run_daily_4etfs.sh

# 查看状态
launchctl list | grep etf-daily-4etfs

# 查看日志
tail -f logs/etf_daily_*.log
```

---

## 📂 输出格式

### 目录结构

```
~/etf_data_historical/
├── 159915/
│   └── 202603/
│       ├── 159915_20260318_1min.csv
│       ├── 159915_20260319_1min.csv
│       └── ...
├── 159901/
│   └── 202603/
└── ...
```

### CSV 格式

```csv
day,open,high,low,close,volume,amount，代码，名称，交易所，发行人，周期
2026-03-19 09:31:00,3.297,3.312,3.297,3.309,53934000,178197453.19,159915，创业板_ETF,SZSE，易方达，1 分钟
2026-03-19 09:32:00,3.309,3.322,3.309,3.320,32552000,107974508.73,159915，创业板_ETF,SZSE，易方达，1 分钟
```

**字段说明**：
- `day`: 时间戳
- `open/high/low/close`: 开高低收价格
- `volume/amount`: 成交量/成交额
- `代码/名称/交易所/发行人`: 元数据
- `周期`: 数据周期（1 分钟/5 分钟等）

---

## 🛠️ 文件说明

| 文件 | 说明 |
|------|------|
| `etf_collector_minute.py` | 分钟线采集主程序 |
| `etf_collector_historical.py` | 历史数据采集程序 |
| `etf_collector.py` | 日线采集程序（旧版） |
| `run_daily_4etfs.sh` | 每日执行脚本（4 个 ETF） |
| `install_daily_4etfs.sh` | 定时任务安装脚本 |
| `test_akshare_minute.py` | 测试脚本 |
| `README.md` | 本文档 |
| `DAILY_TASK_GUIDE.md` | 定时任务详细指南 |

---

## ⚠️ 注意事项

### 数据限制

1. **历史数据长度**: 新浪数据源仅保留最近 10-15 个交易日的分钟线数据
2. **交易时间**: 非交易时间获取的数据可能不完整
3. **数据延迟**: 可能存在 1-2 分钟延迟

### 不支持的 ETF

以下 ETF 新浪数据源不支持，建议使用 Tushare：
- 上证 50ETF (510050)
- 科创 50ETF (588080, 588000)
- 中证 500ETF (510500, 159922)

**替代方案**：
- [Tushare](https://tushare.pro/) - 需要 2000+ 积分
- [聚宽](https://www.joinquant.com/) - 量化平台
- [米筐](https://www.ricequant.com/) - 量化平台

---

## 🔧 故障排查

### akshare 未安装

```bash
pip3 install akshare pandas -U
```

### 获取数据失败

```bash
# 测试网络连接
python3 -c "import akshare as ak; print(ak.stock_zh_a_minute(symbol='sz159915', period='1').head())"

# 检查 akshare 版本
python3 -c "import akshare; print(akshare.__version__)"

# 升级 akshare
pip3 install akshare -U
```

### 定时任务未执行

```bash
# 查看任务状态
launchctl list | grep etf-daily-4etfs

# 查看日志
tail -f logs/launchd_stderr.log

# 重新加载
launchctl unload ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
launchctl load ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
```

---

## 📊 数据分析示例

### 使用 pandas 读取

```python
import pandas as pd

# 读取 CSV
df = pd.read_csv('~/etf_data_historical/159915/202603/159915_20260319_1min.csv')

# 转换时间
df['day'] = pd.to_datetime(df['day'])

# 设置索引
df.set_index('day', inplace=True)

# 查看基本信息
print(df.info())
print(df.describe())
```

### 计算技术指标

```python
# 移动平均线
df['MA5'] = df['close'].rolling(window=5).mean()
df['MA10'] = df['close'].rolling(window=10).mean()

# 收益率
df['return'] = df['close'].pct_change()

# 波动率
df['volatility'] = df['return'].rolling(window=20).std()
```

### 绘制走势图

```python
import matplotlib.pyplot as plt

plt.figure(figsize=(14, 6))
plt.plot(df.index, df['close'], linewidth=0.5)
plt.title('创业板 ETF (159915) 价格走势')
plt.xlabel('时间')
plt.ylabel('价格')
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

---

## 📚 相关资源

- [akshare 官方文档](https://akshare.akfamily.xyz/)
- [akshare GitHub](https://github.com/akfamily/akshare)
- [新浪财经](http://vip.stock.finance.sina.com.cn/)
- [Tushare](https://tushare.pro/)
- [深交所期权](http://www.szse.cn/market/option/)

---

## 📝 更新日志

### v2.0.0 (2026-03-30)
- ✅ 新增分钟线数据采集
- ✅ 新增历史数据按天存储
- ✅ 新增定时任务（每天 16:30）
- ✅ 新增 4 个核心 ETF 批量采集
- ✅ 优化错误处理和重试机制

### v1.0.0 (2026-03-30)
- ✅ 初始版本
- ✅ 日线数据采集
- ✅ 多数据源支持

---

## 📄 许可证

MIT License

---

## 👤 作者

**Airxia**

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📞 支持

如有问题，请提交 Issue 或联系作者。

---

**⭐ 如果这个项目对你有帮助，请给一个 Star！**
