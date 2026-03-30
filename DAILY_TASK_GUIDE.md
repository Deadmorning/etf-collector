# ETF 定时采集任务 - 4 个核心 ETF

## 📋 配置说明

**采集时间**: 每个交易日 16:30  
**采集标的**: 4 个核心 ETF

| # | ETF 名称 | 代码 | 交易所 | 发行人 |
|---|----------|------|--------|--------|
| 1 | 创业板 ETF | 159915 | SZSE | 易方达 |
| 2 | 深证 100ETF | 159901 | SZSE | 易方达 |
| 3 | 沪深 300ETF | 510300 | SSE | 华泰柏瑞 |
| 4 | 沪深 300ETF | 159919 | SZSE | 嘉实 |

---

## 🚀 安装定时任务

### 一步安装

```bash
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
./install_daily_4etfs.sh
```

### 安装后效果

- ✅ 周一到周五 每天 16:30 自动执行
- ✅ 自动采集当月数据
- ✅ 自动保存为 CSV 文件
- ✅ 自动记录日志

---

## 📂 文件说明

| 文件 | 说明 |
|------|------|
| `run_daily_4etfs.sh` | 主执行脚本 |
| `install_daily_4etfs.sh` | 安装脚本 |
| `logs/` | 日志目录 |
| `~/etf_data_historical/` | 数据目录 |

---

## 📊 数据输出

### 目录结构

```
~/etf_data_historical/
├── 159915/202603/
│   ├── 159915_20260318_1min.csv
│   ├── 159915_20260319_1min.csv
│   └── ...
├── 159901/202603/
├── 510300/202603/
└── 159919/202603/
```

### 文件命名

```
{代码}_{日期}_{周期}.csv
示例：159915_20260319_1min.csv
```

---

## 🔧 管理命令

### 查看任务状态

```bash
launchctl list | grep etf-daily-4etfs
```

### 手动触发一次

```bash
launchctl start com.user.etf-daily-4etfs
```

或直接运行：
```bash
./run_daily_4etfs.sh
```

### 查看日志

```bash
# 最新日志
tail -f logs/etf_daily_$(date +%Y%m%d)*.log

# launchd 日志
tail -f logs/launchd_stdout.log
tail -f logs/launchd_stderr.log
```

### 停止任务

```bash
launchctl unload ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
```

### 重新启动

```bash
launchctl unload ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
launchctl load ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
```

### 卸载任务

```bash
launchctl unload ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
rm ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
```

---

## 📝 测试运行

### 立即测试

```bash
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
./run_daily_4etfs.sh
```

### 预期输出

```
==========================================
ETF 数据定时采集 - 4 个核心 ETF
开始时间：2026-03-30 23:50:24
==========================================

----------------------------------------
正在采集：159915
----------------------------------------
✓ 159915 采集成功

----------------------------------------
正在采集：159901
----------------------------------------
✓ 159901 采集成功

----------------------------------------
正在采集：510300
----------------------------------------
✓ 510300 采集成功

----------------------------------------
正在采集：159919
----------------------------------------
✓ 159919 采集成功

==========================================
采集完成
成功：4/4
失败：0/4
==========================================
```

---

## ⚠️ 注意事项

### 1. 交易时间

- **A 股收盘**: 15:00
- **采集时间**: 16:30（收盘后 1.5 小时）
- **周末节假日**: 自动跳过（仅周一到周五执行）

### 2. 数据范围

- **当前月份**: 自动采集当月数据
- **历史数据**: 新浪数据源仅保留最近 10-15 个交易日

### 3. 网络要求

需要稳定的网络连接访问：
- 新浪财经 API

### 4. 磁盘空间

- 每天约 4 个文件 × 25KB = 100KB
- 每月约 2GB（包含所有交易日）

---

## 🔍 故障排查

### 采集失败

```bash
# 1. 检查网络连接
ping vip.stock.finance.sina.com.cn

# 2. 检查 akshare
python3 -c "import akshare; print(akshare.__version__)"

# 3. 手动测试
python3 etf_collector_historical.py -c 159915 -y 2026 -m 3 -p 1
```

### 定时任务未执行

```bash
# 1. 检查任务状态
launchctl list | grep etf-daily-4etfs

# 2. 查看 launchd 日志
tail -f logs/launchd_stderr.log

# 3. 重新加载任务
launchctl unload ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
launchctl load ~/Library/LaunchAgents/com.user.etf-daily-4etfs.plist
```

### 修改采集时间

编辑 `install_daily_4etfs.sh`，修改：

```xml
<key>Hour</key>
<integer>16</integer>  <!-- 改为其他小时 -->
<key>Minute</key>
<integer>30</integer>  <!-- 改为其他分钟 -->
```

然后重新运行安装脚本。

---

## 📞 支持

- **程序位置**: `/Users/oc/.jvs/.openclaw/workspace/etf_collector/`
- **日志位置**: `/Users/oc/.jvs/.openclaw/workspace/etf_collector/logs/`
- **数据位置**: `~/etf_data_historical/`

---

**创建时间**: 2026-03-30  
**版本**: 1.0.0  
**状态**: ✅ 测试通过
