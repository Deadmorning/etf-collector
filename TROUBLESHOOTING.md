# ETF 数据自动采集程序 - 故障排查指南

## 当前状态

**已知问题**: 东方财富 API (fund_etf_spot_em) 当前连接失败

**错误信息**: `('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))`

**可能原因**:
1. 东方财富 API 服务器临时维护或过载
2. 网络连接问题（防火墙、代理等）
3. API 限流（短时间内请求过多）
4. akshare 库版本兼容性问题

## 故障排查步骤

### 1. 测试网络连接

```bash
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
python3 etf_collector.py --test
```

### 2. 检查 akshare 版本

```bash
python3 -c "import akshare; print(ak.__version__)"
```

建议版本：1.15.0 或更高

### 3. 升级 akshare

```bash
pip3 install akshare -U --force-reinstall
```

### 4. 检查网络环境

```bash
# 测试是否能访问东方财富
curl -I "https://push2.eastmoney.com"

# 如果在中国大陆，检查是否需要代理
# 如果在海外，可能需要使用国内代理
```

### 5. 使用备用数据源

程序已内置多个数据源，会自动尝试：

1. **fund_etf_spot_em** - ETF 实时行情（东方财富）
2. **stock_zh_a_daily** - A 股日线数据（新浪）
3. **fund_etf_hist_em** - ETF 历史数据（东方财富）

如果某个数据源失败，程序会自动尝试下一个。

### 6. 手动测试单个 ETF

```bash
# 测试单个 ETF，查看详细错误
python3 etf_collector.py -c 159915 -v

# 使用不同的数据源
python3 -c "
import akshare as ak
import pandas as pd

# 方法 1: 新浪日线数据
df = ak.stock_zh_a_daily(symbol='sz159915', start_date='20260101', end_date='20260330')
print(df.head())
print(f'数据行数：{len(df)}')
"
```

### 7. 检查防火墙/代理设置

```bash
# 查看代理设置
echo $http_proxy
echo $https_proxy

# 如果有代理，可能需要配置
export http_proxy=http://your-proxy:port
export https_proxy=http://your-proxy:port
```

### 8. 使用 Tushare 作为替代（需要 API Key）

如果 akshare 持续无法使用，可以考虑使用 Tushare：

```bash
# 安装 tushare
pip3 install tushare

# 注册获取 Token: https://tushare.pro/
# 然后在代码中使用:
import tushare as ts
ts.set_token('your_token')

# 获取 ETF 数据
df = ts.etf_daily(ts_code='159915.SZ')
```

## 定时任务故障排查

### 查看日志

```bash
# 查看最新日志
tail -f ~/etf_collector/logs/etf_collector_$(date +%Y%m%d).log

# 查看 launchd 错误日志
tail -f ~/etf_collector/logs/launchd_stderr.log
```

### 手动触发定时任务

```bash
# macOS launchd
launchctl start com.user.etf-collector

# 或手动运行脚本
~/etf_collector/run_daily.sh
```

### 检查定时任务状态

```bash
# 查看 launchd 任务
launchctl list | grep etf-collector

# 查看 crontab
crontab -l
```

## 数据质量检查

### 验证 CSV 文件

```bash
# 查看最新文件
ls -lt ~/etf_data/ | head -5

# 查看文件内容
head -10 ~/etf_data/159915_*.csv
```

### 检查数据完整性

```python
import pandas as pd
from pathlib import Path

data_dir = Path.home() / 'etf_data'
files = list(data_dir.glob('*.csv'))

print(f"总文件数：{len(files)}")

for f in files[:5]:  # 检查前 5 个文件
    df = pd.read_csv(f)
    print(f"{f.name}: {len(df)} 行，{len(df.columns)} 列")
```

## 常见问题

### Q: "akshare not found"
**A**: 安装 akshare
```bash
pip3 install akshare pandas -U
```

### Q: "Permission denied"
**A**: 添加执行权限
```bash
chmod +x etf_collector.py run_daily.sh install_cron_macos.sh
```

### Q: 定时任务没有执行
**A**: 检查日志，确认任务已加载
```bash
launchctl list | grep etf-collector
tail -f logs/launchd_stderr.log
```

### Q: 数据不完整或缺失
**A**: 
1. 检查是否是交易日（周末和节假日无数据）
2. 检查网络连接
3. 尝试手动运行采集程序

### Q: CSV 文件乱码
**A**: 使用 UTF-8-SIG 编码打开，或用 Excel 直接打开（已自动处理）

## 联系支持

如果以上方法都无法解决问题：

1. 检查 akshare GitHub Issues: https://github.com/akfamily/akshare/issues
2. 查看 akshare 文档：https://akshare.akfamily.xyz/
3. 检查网络连接和防火墙设置

## 临时解决方案

如果 API 持续不可用，可以：

1. **手动下载数据**：从东方财富网、同花顺等网站手动下载
2. **使用其他数据源**：Tushare、Wind、Choice 等
3. **延后执行**：等待 API 恢复后再运行

---

**最后更新**: 2026-03-30  
**版本**: 1.1.0
