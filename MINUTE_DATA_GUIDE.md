# ETF 分钟线数据采集 - 完整指南

## ✅ 测试结果（2026-03-30 21:50）

**成功接口**：`stock_zh_a_minute`（新浪数据源）

```
✓ 成功获取 1970 条 1 分钟数据
数据字段：['day', 'open', 'high', 'low', 'close', 'volume', 'amount']
```

**数据已保存**：
```
/Users/oc/etf_data_minute/1min/159915_创业板_ETF_1min_20260330_215111.csv
```

---

## 📊 支持的 ETF 标的

| 代码 | 名称 | 交易所 | 发行人 |
|------|------|--------|--------|
| 159915 | 创业板 ETF | SZSE | 易方达 |
| 159901 | 深证 100ETF | SZSE | 易方达 |
| 510300 | 沪深 300ETF | SSE | 华泰柏瑞 |
| 159919 | 沪深 300ETF | SZSE | 嘉实 |
| 510050 | 上证 50ETF | SSE | 华夏 |
| 588080 | 科创 50ETF | SSE | 易方达 |
| 588000 | 科创 50ETF | SSE | 华夏 |
| 510500 | 中证 500ETF | SSE | 南方 |
| 159922 | 中证 500ETF | SZSE | 嘉实 |

---

## ⏱️ 支持的分钟周期

| 周期参数 | 说明 | 数据量（约） |
|----------|------|--------------|
| `-p 1` | 1 分钟线 | 240 条/交易日 |
| `-p 5` | 5 分钟线 | 48 条/交易日 |
| `-p 15` | 15 分钟线 | 16 条/交易日 |
| `-p 30` | 30 分钟线 | 8 条/交易日 |
| `-p 60` | 60 分钟线 | 4 条/交易日 |

---

## 🚀 快速开始

### 1. 采集单个 ETF

```bash
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector

# 采集创业板 ETF 的 1 分钟数据
python3 etf_collector_minute.py -c 159915 -p 1

# 采集沪深 300ETF 的 5 分钟数据
python3 etf_collector_minute.py -c 510300 -p 5
```

### 2. 采集所有 ETF

```bash
# 采集所有 ETF 的 1 分钟数据
python3 etf_collector_minute.py

# 采集所有 ETF 的 5 分钟数据
python3 etf_collector_minute.py -p 5

# 采集所有 ETF 的 15 分钟数据
python3 etf_collector_minute.py -p 15
```

### 3. 指定输出目录

```bash
python3 etf_collector_minute.py -o /path/to/your/data
```

---

## 📂 输出文件结构

```
~/etf_data_minute/
├── 1min/
│   ├── 159915_创业板_ETF_1min_20260330_215111.csv
│   ├── 510300_沪深 300ETF_1min_20260330_215112.csv
│   └── ...
├── 5min/
│   ├── 159915_创业板_ETF_5min_20260330_215200.csv
│   └── ...
├── 15min/
├── 30min/
└── 60min/
```

---

## 📋 CSV 数据格式

### 字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| day | 时间戳 | 2026-03-30 14:55:00 |
| open | 开盘价 | 3.264 |
| high | 最高价 | 3.264 |
| low | 最低价 | 3.263 |
| close | 收盘价 | 3.264 |
| volume | 成交量 | 3,342,600 |
| amount | 成交额 | 10,908,722 |
| 代码 | ETF 代码 | 159915 |
| 名称 | ETF 名称 | 创业板 ETF |
| 交易所 | 交易所 | SZSE |
| 发行人 | 发行人 | 易方达 |
| 周期 | 数据周期 | 1 分钟 |

### 数据样例

```csv
day,open,high,low,close,volume,amount，代码，名称，交易所，发行人，周期
2026-03-30 14:54:00,3.264,3.265,3.263,3.264,2250600,7345266.52,159915，创业板 ETF,SZSE，易方达，1 分钟
2026-03-30 14:55:00,3.264,3.264,3.263,3.264,3342600,10908722.02,159915，创业板 ETF,SZSE，易方达，1 分钟
2026-03-30 14:56:00,3.264,3.264,3.263,3.264,2441200,7966909.08,159915，创业板 ETF,SZSE，易方达，1 分钟
```

---

## ⏰ 定时采集建议

### 方案 1：每天收盘后采集一次

```bash
# 编辑 crontab
crontab -e

# 添加：每天 15:30 采集 1 分钟数据（收盘后 30 分钟）
30 15 * * 1-5 cd /Users/oc/.jvs/.openclaw/workspace/etf_collector && python3 etf_collector_minute.py -p 1
```

### 方案 2：盘中实时采集（每 5 分钟）

```bash
# 每 5 分钟采集一次（9:35-15:00）
*/5 9-15 * * 1-5 cd /Users/oc/.jvs/.openclaw/workspace/etf_collector && python3 etf_collector_minute.py -p 5 -c 159915
```

### 方案 3：使用 macOS launchd

创建定时任务配置文件（参考 `install_cron_macos.sh`）

---

## 🔧 高级用法

### 1. 批量采集多个周期

```bash
#!/bin/bash
# 采集所有周期的数据

cd /Users/oc/.jvs/.openclaw/workspace/etf_collector

for period in 1 5 15 30 60; do
    echo "采集 ${period}分钟数据..."
    python3 etf_collector_minute.py -p $period
done
```

### 2. 只采集指定 ETF 的多个周期

```bash
# 采集创业板 ETF 的所有周期
for period in 1 5 15 30; do
    python3 etf_collector_minute.py -c 159915 -p $period
done
```

### 3. JSON 格式输出（用于程序调用）

```bash
python3 etf_collector_minute.py -c 159915 -p 1 --json
```

输出：
```json
{
  "timestamp": "2026-03-30T21:51:11.123456",
  "code": "159915",
  "period": "1",
  "success": true,
  "file": "/Users/oc/etf_data_minute/1min/159915_创业板_ETF_1min_20260330_215111.csv",
  "rows": 1970
}
```

---

## 📊 数据分析示例

### 使用 pandas 读取数据

```python
import pandas as pd

# 读取 CSV 文件
df = pd.read_csv('~/etf_data_minute/1min/159915_创业板_ETF_1min_20260330_215111.csv')

# 转换时间列
df['day'] = pd.to_datetime(df['day'])

# 设置时间索引
df.set_index('day', inplace=True)

# 查看基本信息
print(df.info())
print(df.describe())

# 绘制价格走势图
df['close'].plot(title='创业板 ETF 1 分钟价格走势')
```

### 计算技术指标

```python
# 计算移动平均线
df['MA5'] = df['close'].rolling(window=5).mean()
df['MA10'] = df['close'].rolling(window=10).mean()

# 计算收益率
df['return'] = df['close'].pct_change()

# 计算波动率
df['volatility'] = df['return'].rolling(window=20).std()
```

---

## ⚠️ 注意事项

1. **交易时间**：A 股交易时间为 9:30-11:30, 13:00-15:00
   - 非交易时间获取的数据可能不完整

2. **数据延迟**：可能存在 1-2 分钟延迟

3. **请求频率**：程序已内置延时，避免请求过快

4. **存储空间**：
   - 1 分钟数据：约 240 条/天/ETF
   - 9 个 ETF × 240 条 × 100 字节 ≈ 216KB/天

5. **复权方式**：默认使用前复权（`adjust="qfq"`）

---

## 🔍 故障排查

### 获取数据失败

```bash
# 测试网络连接
python3 -c "import akshare as ak; print(ak.stock_zh_a_minute(symbol='sz159915', period='1').head())"

# 检查 akshare 版本
python3 -c "import akshare; print(akshare.__version__)"

# 升级 akshare
pip3 install akshare -U
```

### 数据不完整

- 确认是否在交易时间内
- 检查网络连接
- 稍后重试（可能是临时问题）

---

## 📞 支持资源

- **akshare 文档**: https://akshare.akfamily.xyz/
- **新浪财经**: http://vip.stock.finance.sina.com.cn/
- **项目文件**: `/Users/oc/.jvs/.openclaw/workspace/etf_collector/`

---

**更新时间**: 2026-03-30 21:51  
**版本**: 2.0.0  
**状态**: ✅ 测试通过，可正常使用
