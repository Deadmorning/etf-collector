#!/bin/bash
#
# ETF 数据定时采集脚本 - 4 个核心 ETF
# 执行时间：每个交易日 16:30
# 采集标的：
#   - 创业板 ETF (159915)
#   - 深证 100ETF (159901)
#   - 沪深 300ETF (510300)
#   - 沪深 300ETF (159919)
#

set -e

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="${SCRIPT_DIR}/etf_collector_historical.py"

# 输出目录
OUTPUT_BASE="${HOME}/etf_data_historical"

# 日志目录
LOG_DIR="${SCRIPT_DIR}/logs"
mkdir -p "${LOG_DIR}"

# 日志文件
LOG_FILE="${LOG_DIR}/etf_daily_$(date +%Y%m%d_%H%M%S).log"

# 当前日期（用于确定采集月份）
YEAR=$(date +%Y)
MONTH=$(date +%-m)

echo "=========================================="
echo "ETF 数据定时采集 - 4 个核心 ETF"
echo "开始时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "=========================================="

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到 python3"
    exit 1
fi

# 检查 akshare 是否安装
if ! python3 -c "import akshare" 2>/dev/null; then
    echo "❌ 错误：akshare 未安装"
    echo "请运行：pip3 install akshare pandas -U"
    exit 1
fi

# ETF 列表
declare -a ETF_CODES=(
    "159915"  # 创业板 ETF
    "159901"  # 深证 100ETF
    "510300"  # 沪深 300ETF
    "159919"  # 沪深 300ETF
)

# 采集结果
SUCCESS_COUNT=0
FAILED_COUNT=0

# 逐个采集 ETF
for code in "${ETF_CODES[@]}"; do
    echo ""
    echo "----------------------------------------"
    echo "正在采集：${code}"
    echo "----------------------------------------"
    
    # 执行采集
    if python3 "${PYTHON_SCRIPT}" -c "${code}" -y "${YEAR}" -m "${MONTH}" -p 1 2>&1 | tee -a "${LOG_FILE}"; then
        SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
        echo "✓ ${code} 采集成功"
    else
        FAILED_COUNT=$((FAILED_COUNT + 1))
        echo "✗ ${code} 采集失败"
    fi
    
    # 间隔 2 秒，避免请求过快
    sleep 2
done

# 汇总报告
echo ""
echo "=========================================="
echo "采集完成"
echo "完成时间：$(date '+%Y-%m-%d %H:%M:%S')"
echo "成功：${SUCCESS_COUNT}/4"
echo "失败：${FAILED_COUNT}/4"
echo "日志文件：${LOG_FILE}"
echo "=========================================="

# 如果有失败，返回错误码
if [ ${FAILED_COUNT} -gt 0 ]; then
    exit 1
fi

exit 0
