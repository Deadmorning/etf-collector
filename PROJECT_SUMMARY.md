# ETF 数据自动采集程序 - 项目总结

## 项目概述

为 ETF 数据自动采集创建的完整解决方案，支持 9 个主流 ETF 标的，具备定时任务、日志记录、故障恢复等功能。

## 交付文件

```
etf_collector/
├── etf_collector.py          # 主程序（11.4KB）
├── run_daily.sh              # 每日执行脚本
├── install_cron_macos.sh     # macOS 定时任务安装脚本
├── quickstart.sh             # 快速开始脚本
├── README.md                 # 使用文档
├── TROUBLESHOOTING.md        # 故障排查指南
└── PROJECT_SUMMARY.md        # 本文件
```

## 功能特性

### ✅ 已实现

1. **多 ETF 支持**
   - 创业板 ETF (159915)
   - 深证 100ETF (159901)
   - 沪深 300ETF (510300, 159919)
   - 上证 50ETF (510050)
   - 科创 50ETF (588080, 588000)
   - 中证 500ETF (510500, 159922)

2. **数据采集**
   - 使用 akshare 获取 ETF 日线数据
   - 多数据源自动切换（东方财富、新浪）
   - 自动重试机制（指数退避）

3. **数据存储**
   - CSV 格式，UTF-8-SIG 编码（Excel 兼容）
   - 按标的分别存储
   - 自动创建目录结构

4. **定时任务**
   - macOS launchd 支持（推荐）
   - cron 支持
   - 周一到周五 16:00 执行

5. **日志记录**
   - 每日采集日志
   - 错误日志
   - launchd 专用日志

6. **命令行接口**
   - 采集所有 ETF
   - 采集单个 ETF
   - 列出支持的标的
   - 测试网络连接
   - JSON 格式输出

## 使用方法

### 快速开始

```bash
cd /Users/oc/.jvs/.openclaw/workspace/etf_collector
./quickstart.sh
```

### 手动采集

```bash
# 采集所有 ETF
python3 etf_collector.py

# 采集单个 ETF
python3 etf_collector.py -c 159915

# 指定输出目录
python3 etf_collector.py -o /path/to/data

# 测试连接
python3 etf_collector.py --test
```

### 安装定时任务

```bash
# macOS launchd（推荐）
./install_cron_macos.sh

# 或使用 crontab
crontab -e
# 添加：0 16 * * 1-5 /path/to/etf_collector/run_daily.sh
```

## 技术细节

### 数据源

1. **fund_etf_spot_em** - ETF 实时行情（东方财富）
   - 优点：实时数据，包含多个字段
   - 缺点：可能受网络影响

2. **stock_zh_a_daily** - A 股日线数据（新浪）
   - 优点：稳定可靠
   - 缺点：需要指定日期范围

3. **fund_etf_hist_em** - ETF 历史数据（东方财富）
   - 优点：专门针对 ETF
   - 缺点：可能需要调整参数

### 数据格式

CSV 文件包含以下字段（根据数据源可能有所不同）：

```csv
date,open,close,high,low,volume,代码，名称，交易所，发行人
2026-03-30,1.234,1.256,1.260,1.230,12345678,159915，创业板 ETF,SZSE，易方达
```

### 文件命名

```
{代码}_{名称}_{时间戳}.csv
示例：159915_创业板 ETF_20260330_160000.csv
```

## 当前状态

### ⚠️ 已知问题

**东方财富 API 连接失败**

错误：`('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))`

可能原因：
- 东方财富 API 服务器临时维护
- 网络连接问题
- API 限流

解决方案：
1. 程序会自动尝试多个数据源
2. 稍后重试（可能是临时问题）
3. 检查网络环境和代理设置
4. 详见 TROUBLESHOOTING.md

### ✅ 正常功能

- 程序结构和逻辑完整
- 命令行接口正常工作
- 多数据源自动切换
- 错误处理和重试机制
- 文件保存功能
- 定时任务配置

## 扩展建议

### 短期改进

1. **添加更多数据源**
   - Tushare（需要 API Key）
   - 新浪财经 API
   - 腾讯财经 API

2. **数据验证**
   - 检查数据完整性
   - 验证价格合理性
   - 去重处理

3. **通知功能**
   - 采集成功/失败通知
   - 邮件/微信推送

### 长期改进

1. **数据库存储**
   - SQLite/MySQL 存储
   - 数据查询接口
   - 历史数据管理

2. **数据分析**
   - 收益率计算
   - 波动率分析
   - 相关性分析

3. **Web 界面**
   - 数据可视化
   - 任务管理
   - 配置界面

## 依赖环境

- Python 3.8+
- akshare >= 1.15.0
- pandas >= 1.5.0
- macOS 或 Linux

## 项目结构

```
etf_collector/
├── etf_collector.py          # 主程序
│   ├── ETF_CONFIG            # ETF 配置
│   ├── get_etf_daily_data()  # 数据获取
│   ├── save_to_csv()         # 文件保存
│   ├── collect_all_etfs()    # 批量采集
│   └── main()                # 命令行入口
│
├── run_daily.sh              # 每日执行脚本
│   ├── 环境检查
│   ├── 日志记录
│   └── 执行采集
│
├── install_cron_macos.sh     # 定时任务安装
│   ├── 创建 launchd plist
│   ├── 加载任务
│   └── 管理命令
│
├── quickstart.sh             # 快速开始
│   ├── 依赖安装
│   ├── 连接测试
│   └── 示例运行
│
├── README.md                 # 使用文档
├── TROUBLESHOOTING.md        # 故障排查
└── logs/                     # 日志目录（运行时创建）
```

## 测试清单

- [x] 程序结构完整
- [x] 命令行参数解析
- [x] ETF 列表显示
- [x] 多数据源支持
- [x] 错误处理和重试
- [x] CSV 文件保存
- [x] 定时任务配置
- [x] 日志记录
- [ ] 实际数据采集（依赖网络）
- [ ] 定时任务执行（需安装后验证）

## 下一步

1. **等待网络恢复**：东方财富 API 可能是临时问题
2. **测试数据源**：运行 `python3 etf_collector.py --test`
3. **安装定时任务**：运行 `./install_cron_macos.sh`
4. **监控运行**：检查日志文件

## 联系与支持

- akshare 文档：https://akshare.akfamily.xyz/
- akshare GitHub: https://github.com/akfamily/akshare
- 故障排查：见 TROUBLESHOOTING.md

---

**创建时间**: 2026-03-30  
**版本**: 1.1.0  
**作者**: Airxia
