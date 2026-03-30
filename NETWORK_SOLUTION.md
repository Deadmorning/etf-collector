# ETF 数据采集 - 网络问题解决方案

## ⚠️ 当前问题

**akshare 所有数据源连接失败**

错误信息：
```
('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))
```

**原因分析**：
1. 东方财富 API 接口可能对自动化请求有限制
2. 网络连接不稳定或被防火墙拦截
3. akshare 依赖的 API 接口临时不可用

## ✅ 解决方案

### 方案一：使用 Tushare（推荐）

Tushare 是稳定的金融数据接口，免费版足够日常使用。

**步骤**：

1. **注册获取 Token**
   - 访问：https://tushare.pro/
   - 免费注册账号
   - 登录后在个人中心获取 Token

2. **安装依赖**
   ```bash
   pip3 install tushare pandas -U
   ```

3. **设置 Token**
   ```bash
   export TUSHARE_TOKEN='your_token_here'
   ```

4. **运行程序**
   ```bash
   cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
   python3 etf_collector_tushare.py
   ```

**优点**：
- ✅ 数据稳定可靠
- ✅ 支持所有主流 ETF
- ✅ 免费版本足够使用
- ✅ 有官方文档和支持

**缺点**：
- ⚠️ 需要注册获取 Token
- ⚠️ 免费版有积分限制（但基础数据免费）

---

### 方案二：等待 akshare 恢复

如果只是临时网络问题，可以稍后重试：

```bash
# 测试连接
python3 etf_collector.py --test

# 采集单个 ETF 测试
python3 etf_collector.py -c 159915
```

---

### 方案三：使用其他数据源

#### 1. 新浪财经 API（直接 HTTP 请求）

```python
import pandas as pd
import requests

# 示例：获取创业板 ETF 数据
url = "http://hq.sinajs.cn/list=sz159915"
response = requests.get(url)
print(response.text)
```

#### 2. 腾讯财经 API

```python
import pandas as pd

# 获取 ETF 历史数据
df = pd.read_csv(
    "http://web.ifzq.gtimg.cn/fund/newfund/fundSsgz/getSsgz?code=159915"
)
```

#### 3. Yahoo Finance（如果支持）

```python
import yfinance as yf

etf = yf.Ticker("159915.SZ")
df = etf.history(period="1mo")
```

---

## 📝 Tushare 版本使用说明

### 快速开始

```bash
# 1. 设置 Token（替换为你的实际 Token）
export TUSHARE_TOKEN='abc123xyz456'

# 2. 运行采集程序
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
python3 etf_collector_tushare.py

# 3. 或采集单个 ETF
python3 etf_collector_tushare.py -c 159915.SZ
```

### 支持的 ETF

| 代码 | 名称 | 发行人 |
|------|------|--------|
| 159915.SZ | 创业板 ETF | 易方达 |
| 159901.SZ | 深证 100ETF | 易方达 |
| 510300.SH | 沪深 300ETF | 华泰柏瑞 |
| 159919.SZ | 沪深 300ETF | 嘉实 |
| 510050.SH | 上证 50ETF | 华夏 |
| 588080.SH | 科创 50ETF | 易方达 |
| 588000.SH | 科创 50ETF | 华夏 |
| 510500.SH | 中证 500ETF | 南方 |
| 159922.SZ | 中证 500ETF | 嘉实 |

### 输出文件

- **默认目录**: `~/etf_data_tushare/`
- **格式**: CSV（UTF-8-SIG 编码）
- **字段**: trade_date, open, high, low, close, pre_close, change, pct_chg, vol, amount, 发行人

---

## 🔧 故障排查

### Tushare 连接失败

```bash
# 检查 Token 是否设置
echo $TUSHARE_TOKEN

# 测试连接
python3 -c "
import tushare as ts
ts.set_token('your_token')
pro = ts.pro_api()
print(pro.query('fund_daily', ts_code='159915.SZ'))
"
```

### 积分不足

Tushare 免费版有积分限制，如果提示积分不足：

1. **注册完善信息**：完善个人信息可获得积分
2. **每日签到**：登录网站签到获得积分
3. **邀请好友**：邀请注册获得积分
4. **升级会员**：考虑付费升级（可选）

基础 ETF 数据通常是免费的，一般不需要额外积分。

---

## 📊 方案对比

| 特性 | akshare | Tushare | 新浪财经 |
|------|---------|---------|----------|
| 稳定性 | ⚠️ 当前不可用 | ✅ 稳定 | ✅ 稳定 |
| 是否需要 Token | ❌ 不需要 | ✅ 需要 | ❌ 不需要 |
| 数据完整性 | ✅ 完整 | ✅ 完整 | ⚠️ 基础 |
| 使用难度 | ⭐ 简单 | ⭐⭐ 中等 | ⭐⭐⭐ 较复杂 |
| 推荐度 | ⚠️ 暂时不推荐 | ✅ 推荐 | ⭐ 备选 |

---

## 🎯 建议

**短期方案**：使用 Tushare 版本（`etf_collector_tushare.py`）

**长期方案**：
1. 等待 akshare 恢复后继续使用
2. 或者迁移到 Tushare（更稳定）
3. 考虑多个数据源互为备份

---

## 📞 支持资源

- **Tushare 官网**: https://tushare.pro/
- **Tushare 文档**: https://tushare.pro/document/2
- **akshare 官网**: https://akshare.akfamily.xyz/
- **akshare GitHub**: https://github.com/akfamily/akshare

---

**更新时间**: 2026-03-30  
**版本**: 1.2.0
