#!/bin/bash
#
# 安装 ETF 定时采集任务（macOS launchd）
# 每天 16:30 自动执行（交易日）
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLIST_NAME="com.user.etf-daily-4etfs"
PLIST_PATH="${HOME}/Library/LaunchAgents/${PLIST_NAME}.plist"

echo "安装 ETF 定时采集任务 (macOS launchd)..."
echo ""

# 创建 LaunchAgents 目录
mkdir -p "${HOME}/Library/LaunchAgents"

# 创建 plist 文件
cat > "${PLIST_PATH}" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${PLIST_NAME}</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>${SCRIPT_DIR}/run_daily_4etfs.sh</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>${SCRIPT_DIR}</string>
    
    <key>StandardOutPath</key>
    <string>${SCRIPT_DIR}/logs/launchd_stdout.log</string>
    
    <key>StandardErrorPath</key>
    <string>${SCRIPT_DIR}/logs/launchd_stderr.log</string>
    
    <key>StartCalendarInterval</key>
    <array>
        <dict>
            <key>Hour</key>
            <integer>16</integer>
            <key>Minute</key>
            <integer>30</integer>
            <key>Weekday</key>
            <integer>1</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>16</integer>
            <key>Minute</key>
            <integer>30</integer>
            <key>Weekday</key>
            <integer>2</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>16</integer>
            <key>Minute</key>
            <integer>30</integer>
            <key>Weekday</key>
            <integer>3</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>16</integer>
            <key>Minute</key>
            <integer>30</integer>
            <key>Weekday</key>
            <integer>4</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>16</integer>
            <key>Minute</key>
            <integer>30</integer>
            <key>Weekday</key>
            <integer>5</integer>
        </dict>
    </array>
    
    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
EOF

# 加载任务
launchctl unload "${PLIST_PATH}" 2>/dev/null || true
launchctl load "${PLIST_PATH}"

echo ""
echo "✓ 安装完成！"
echo ""
echo "任务配置:"
echo "  - 执行时间：周一到周五 16:30"
echo "  - 采集标的：159915, 159901, 510300, 159919"
echo "  - 日志目录：${SCRIPT_DIR}/logs/"
echo "  - 数据目录：${HOME}/etf_data_historical/"
echo ""
echo "管理命令:"
echo "  - 查看状态：launchctl list | grep ${PLIST_NAME}"
echo "  - 手动运行：launchctl start ${PLIST_NAME}"
echo "  - 停止任务：launchctl unload ${PLIST_PATH}"
echo "  - 重新启动：launchctl unload ${PLIST_PATH} && launchctl load ${PLIST_PATH}"
echo "  - 卸载任务：launchctl unload ${PLIST_PATH} && rm ${PLIST_PATH}"
