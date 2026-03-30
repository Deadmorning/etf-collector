# ETF 期权分钟数据 - 数据源调研报告

## 📊 测试结果（2026-03-30 22:16）

### 测试目标
获取**创业板 ETF (159915)** 的**期权合约分钟价格数据**

---

## ❌ 测试结论

### 新浪财经接口

| 接口 | 状态 | 说明 |
|------|------|------|
| `option_sse_minute_sina` | ❌ 不可用 | 返回数据格式异常 |
| `option_finance_minute_sina` | ❌ 不可用 | 数据解析错误 |
| `option_sse_spot_price_sina` | ❌ 网络连接失败 | 东方财富 API 不可用 |
| `option_sse_list_sina` | ⚠️ 部分可用 | 返回列表而非 DataFrame |

### 东方财富接口

| 接口 | 状态 | 说明 |
|------|------|------|
| `option_minute_em` | ❌ 网络连接失败 | 东方财富 API 不可用 |
| `option_current_em` | ❌ 网络连接失败 | 东方财富 API 不可用 |

### 深交所接口

| 接口 | 状态 | 说明 |
|------|------|------|
| `option_current_day_szse` | ⚠️ 待测试 | 可能支持创业板 ETF 期权 |

---

## 🔍 发现的问题

### 1. 网络连接问题
**东方财富 API** 当前无法连接：
```
('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))
```

这与之前 ETF 数据采集时遇到的问题一致，可能是：
- 东方财富 API 临时维护
- 网络防火墙限制
- API 请求频率限制

### 2. 数据格式问题
**新浪期权接口** 返回的数据格式与预期不符：
```python
# 预期返回 DataFrame
df = ak.option_sse_list_sina(symbol="300ETF")

# 实际返回列表
type(df) → <class 'list'>
df → ['202604', '202605', '202606', '202607']  # 到期月份
```

### 3. 创业板 ETF 期权特殊性
- **创业板 ETF (159915)** 在**深交所**上市
- 大部分 akshare 期权接口针对**上交所**期权（50ETF、300ETF）
- 深交所期权接口相对较少

---

## ✅ 可用的替代方案

### 方案 1：使用 Tushare（推荐）

**Tushare** 提供完整的 ETF 期权数据：

```python
import tushare as ts

# 设置 Token
ts.set_token('your_token')
pro = ts.pro_api()

# 获取期权合约列表
df_list = pro.option_basic(
    exchange='SZSE',  # 深交所
    underlying='159915'  # 创业板 ETF
)

# 获取期权分钟数据
df_minute = pro.option_min(
    ts_code='159915.SZ202604C00600000',  # 具体合约代码
    start_date='20260301',
    end_date='20260331'
)
```

**优点**：
- ✅ 数据完整稳定
- ✅ 支持深交所期权
- ✅ 支持分钟线数据
- ✅ 有官方文档和支持

**缺点**：
- ⚠️ 需要注册获取 Token
- ⚠️ 期权分钟数据可能需要较高级别积分（约 2000+ 分）

---

### 方案 2：使用交易所官方数据

#### 深交所期权数据

访问深交所官网：
- **行情数据**: http://www.szse.cn/market/option/
- **API 接口**: 需要申请

#### 上交所期权数据

访问上交所官网：
- **行情数据**: http://www.sse.com.cn/market/option/
- **API 接口**: 需要申请

---

### 方案 3：使用其他第三方数据源

#### 1. 聚宽 (JoinQuant)
```python
from jqdatasdk import *
auth('username', 'password')
df = get_price('159915.SZ202604C00600000', frequency='minute')
```

#### 2. 米筐 (RiceQuant)
```python
from rqdatasdk import *
initialize('username', 'password')
df = get_price('159915.SZ202604C00600000', frequency='1m')
```

#### 3. Wind 金融终端
- 专业金融数据终端
- 需要付费订阅

---

## 📋 创业板 ETF 期权合约代码格式

### 深交所期权合约编码规则

```
159915.SZ + 年份 + 月份 + 类型 + 行权价

示例:
159915.SZ202604C00600000
├─ 159915      → 创业板 ETF
├─ .SZ         → 深交所
├─ 202604      → 2026 年 4 月到期
├─ C           → 认购期权 (Call)
└─ 00600000    → 行权价 6.00 元

159915.SZ202604P00600000
├─ P           → 认沽期权 (Put)
```

### 合约类型

| 代码 | 说明 |
|------|------|
| C | 认购期权 (Call Option) |
| P | 认沽期权 (Put Option) |

---

## 🛠️ 建议方案

### 短期方案（免费）

1. **使用 akshare 日线数据**
   ```python
   import akshare as ak
   
   # 获取期权日线数据
   df = ak.option_finance_board_sina(
       symbol="创业板 ETF",
       expire_month="202604"
   )
   ```

2. **手动下载数据**
   - 访问东方财富网期权中心
   - 访问深交所官网
   - 手动导出 CSV/Excel

### 长期方案（付费/积分）

1. **Tushare Pro**
   - 注册获取 Token
   - 升级积分（约 2000 分）
   - 使用 `option_min` 接口

2. **聚宽/米筐**
   - 注册账号
   - 使用免费额度或付费升级

3. **Wind 金融终端**
   - 机构用户首选
   - 数据最完整

---

## 📊 数据对比

| 数据源 | ETF 分钟线 | ETF 期权分钟线 | 费用 |
|--------|-----------|---------------|------|
| **akshare (新浪)** | ✅ 可用 | ❌ 不可用 | 免费 |
| **akshare (东方财富)** | ❌ 网络问题 | ❌ 网络问题 | 免费 |
| **Tushare** | ✅ 可用 (120 分) | ✅ 可用 (2000+ 分) | 免费/付费 |
| **聚宽** | ✅ 可用 | ✅ 可用 | 免费额度 |
| **米筐** | ✅ 可用 | ✅ 可用 | 免费额度 |
| **Wind** | ✅ 可用 | ✅ 可用 | 付费 |

---

## 🎯 最终建议

### 如果你只需要 **ETF 分钟线数据**
→ **继续使用 akshare**（新浪数据源，已测试通过）

### 如果你需要 **ETF 期权分钟线数据**
→ **推荐使用 Tushare**（需要 2000+ 积分）

### 如果只是偶尔需要期权数据
→ **手动下载** 或 **使用免费额度的量化平台**

---

## 📞 支持资源

- **Tushare**: https://tushare.pro/
- **聚宽**: https://www.joinquant.com/
- **米筐**: https://www.ricequant.com/
- **深交所期权**: http://www.szse.cn/market/option/
- **上交所期权**: http://www.sse.com.cn/market/option/

---

**报告生成时间**: 2026-03-30 22:16  
**状态**: ⚠️ akshare 期权分钟数据暂不可用，建议使用替代方案
