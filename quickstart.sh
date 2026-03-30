#!/bin/bash
#
# ETF 数据自动采集程序 - 快速开始脚本
# 一键安装依赖、配置定时任务、测试运行
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

echo "=========================================="
echo "ETF 数据自动采集程序 - 快速开始"
echo "=========================================="
echo ""

# 步骤 1: 检查 Python
echo "[1/5] 检查 Python 环境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到 python3"
    echo "请先安装 Python 3.8 或更高版本"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "✓ ${PYTHON_VERSION}"
echo ""

# 步骤 2: 安装依赖
echo "[2/5] 安装依赖..."
echo "正在安装 akshare 和 pandas..."
pip3 install akshare pandas -U --quiet
echo "✓ 依赖安装完成"
echo ""

# 步骤 3: 验证安装
echo "[3/5] 验证安装..."
if python3 -c "import akshare; import pandas" 2>/dev/null; then
    AK_VERSION=$(python3 -c "import akshare; print(akshare.__version__)")
    echo "✓ akshare v${AK_VERSION}"
    echo "✓ pandas 已安装"
else
    echo "❌ 错误：依赖安装失败"
    exit 1
fi
echo ""

# 步骤 4: 测试数据源
echo "[4/5] 测试数据源连接..."
python3 etf_collector.py --test
echo ""

# 步骤 5: 尝试采集一个 ETF
echo "[5/5] 测试采集单个 ETF..."
python3 etf_collector.py -c 159915
echo ""

# 完成
echo "=========================================="
echo "✓ 快速开始完成！"
echo "=========================================="
echo ""
echo "下一步:"
echo "1. 如果测试成功，可以安装定时任务:"
echo "   ./install_cron_macos.sh"
echo ""
echo "2. 手动采集所有 ETF:"
echo "   python3 etf_collector.py"
echo ""
echo "3. 查看支持的 ETF 列表:"
echo "   python3 etf_collector.py --list"
echo ""
echo "4. 如果遇到问题，查看故障排查指南:"
echo "   cat TROUBLESHOOTING.md"
echo ""
echo "数据将保存到：${HOME}/etf_data/"
echo ""
