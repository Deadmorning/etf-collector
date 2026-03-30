#!/bin/bash
#
# ETF 数据定时采集任务
# 每天 16:00 自动执行（A 股收盘后）
#
# 安装方法:
# 1. 将此脚本添加到 crontab:
#    crontab -e
#    添加：0 16 * * 1-5 /path/to/etf_collector/run_daily.sh
#
# 2. 或使用 macOS launchd (推荐):
#    见 run_daily_macos.sh
#

set -e

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="${SCRIPT_DIR}/etf_collector.py"

# 输出目录
OUTPUT_DIR="${HOME}/etf_data"

# 日志目录
LOG_DIR="${SCRIPT_DIR}/logs"
mkdir -p "${LOG_DIR}"

# 日志文件
LOG_FILE="${LOG_DIR}/etf_collector_$(date +%Y%m%d).log"

echo "=========================================="
echo "ETF 数据定时采集任务"
echo "开始时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误：未找到 python3"
    exit 1
fi

# 检查 akshare 是否安装
if ! python3 -c "import akshare" 2>/dev/null; then
    echo "错误：akshare 未安装"
    echo "请运行：pip3 install akshare pandas -U"
    exit 1
fi

# 执行采集
echo ""
echo "执行采集..."
python3 "${PYTHON_SCRIPT}" -o "${OUTPUT_DIR}" 2>&1 | tee -a "${LOG_FILE}"

EXIT_CODE=${PIPESTATUS[0]}

echo ""
echo "=========================================="
echo "完成时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "退出码：${EXIT_CODE}"
echo "=========================================="

exit ${EXIT_CODE}
