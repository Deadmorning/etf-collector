# Tushare 积分规则说明

## ETF 数据积分需求

### 📊 不同数据类型的积分要求

| 数据类型 | 接口名称 | 所需积分 | 说明 |
|----------|----------|----------|------|
| **ETF 日线** | `fund_daily` | **120 积分** | ✅ 免费版足够 |
| ETF 分钟线 | `fund_min` | **600-1200 积分** | ⚠️ 需要升级 |
| ETF 实时行情 | `fund_current` | 120 积分 | ✅ 免费版足够 |
| ETF 基本信息 | `fund_basic` | 120 积分 | ✅ 免费版足够 |

### 🎯 你的需求分析

根据你的需求：**每天收盘后 16:00 获取 ETF 日内价格数据**

**有两种理解**：

#### 方案 A：日线数据（推荐，免费）
- **数据内容**：每日的开盘价、最高价、最低价、收盘价、成交量
- **积分需求**：120 积分（注册即送）
- **更新频率**：每日一次
- **是否满足**：✅ 满足"每天收盘后获取"的需求

#### 方案 B：分钟线数据（需要积分）
- **数据内容**：每分钟的行情数据（1 分钟、5 分钟、15 分钟等）
- **积分需求**：600-1200 积分
- **更新频率**：实时
- **是否必要**：❌ 如果只需要日线，没必要

---

## 💰 如何获取积分

### 免费注册获得
| 方式 | 积分 | 说明 |
|------|------|------|
| 注册账号 | +120 分 | 默认赠送 |
| 完善信息 | +100 分 | 填写个人资料 |
| 每日签到 | +5 分/天 | 持续签到 |
| 邀请好友 | +20 分/人 | 无上限 |

### 付费升级
| 级别 | 价格 | 积分 | 说明 |
|------|------|------|------|
| VIP | 66 元/年 | 2000 分 | 基础数据 |
| VIP+ | 200 元/年 | 5000 分 | 高级数据 |
| 机构版 | 定制 | 定制 | 全部数据 |

---

## ✅ 推荐方案

### 如果你只需要**日线数据**（每日开高低收）

**使用免费版即可**（120 积分足够）：

```bash
# 注册后获得 120 积分
export TUSHARE_TOKEN='your_token'

# 运行采集程序（使用日线数据）
python3 etf_collector_tushare.py
```

**获取的数据字段**：
```csv
ts_code,trade_date,open,high,low,close,pre_close,change,pct_chg,vol,amount
159915.SZ,20260330,1.234,1.260,1.230,1.256,1.240,0.016,1.29,12345678,154321000
```

### 如果你需要**分钟线数据**（每分钟行情）

**需要 600+ 积分**，有以下几种方式：

1. **签到积累**（免费但慢）
   - 每日签到 +5 分
   - 约需 100 天攒够 600 分

2. **邀请好友**（免费较快）
   - 邀请 25 人 × 20 分 = 500 分
   - 加上注册 120 分 = 620 分

3. **付费升级**（最快）
   - VIP 会员 66 元/年 = 2000 分
   - 足够使用所有基础数据

---

## 🔍 替代方案（不需要积分）

### 方案 1：新浪财经 API（免费，无需 Token）

```python
import pandas as pd
import requests

# 获取 ETF 实时行情
def get_etf_spot(code):
    """
    code: 159915 (不需要.SZ/.SH 后缀)
    """
    prefix = 'sz' if code.startswith('1') else 'sh'
    url = f"http://hq.sinajs.cn/list={prefix}{code}"
    response = requests.get(url)
    # 解析返回数据
    print(response.text)

get_etf_spot('159915')
```

### 方案 2：直接爬取网页数据

```python
import pandas as pd

# 东方财富网 ETF 数据
url = "https://quote.eastmoney.com/center/gridlist.html#fund_etf"
# 使用 pandas 读取表格
df = pd.read_html(url)[0]
```

### 方案 3：使用 akshare（等网络恢复）

等 akshare 网络恢复后，可以继续使用免费版，无需积分。

---

## 📝 建议

### 短期方案
1. **注册 Tushare** 获取 120 积分
2. **使用日线数据**（`fund_daily`接口）
3. **满足每日收盘后采集需求**

### 长期方案
1. 如果需要分钟线，考虑**签到积累积分**
2. 或者**付费升级**（66 元/年）
3. 或者**等待 akshare 恢复**

---

## 🚀 快速开始（日线数据）

```bash
# 1. 注册 Tushare
# 访问：https://tushare.pro/

# 2. 获取 Token 后设置
export TUSHARE_TOKEN='your_token_here'

# 3. 测试连接
python3 -c "
import tushare as ts
ts.set_token('your_token')
pro = ts.pro_api()
df = pro.query('fund_daily', ts_code='159915.SZ')
print(df.head())
"

# 4. 运行采集程序
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
python3 etf_collector_tushare.py
```

---

## ❓ 常见问题

**Q: 120 积分够用什么数据？**
A: 所有基础日线数据（股票、ETF、基金），足够日常使用。

**Q: 分钟线数据一定要积分吗？**
A: 是的，Tushare 的分钟线数据需要 600+ 积分。

**Q: 有没有免费的分钟线数据源？**
A: 新浪财经、腾讯财经有免费接口，但稳定性不如 Tushare。

**Q: 积分会过期吗？**
A: 不会，积分永久有效。

---

**总结**：如果你的需求是**每天收盘后获取日线数据**，Tushare 免费版（120 积分）完全够用，不需要额外购买积分！
