#!/usr/bin/env python3
"""
ETF 数据自动采集程序 - Tushare 版本
使用 Tushare API 获取 ETF 数据（需要免费 API Key）

优点：
- 数据稳定可靠
- 支持多种 ETF
- 免费版本足够日常使用

注册获取 Token: https://tushare.pro/
"""

import sys
import os
import json
from datetime import datetime, timedelta
from pathlib import Path

try:
    import tushare as ts
    import pandas as pd
except ImportError:
    print(json.dumps({"error": "缺少依赖", "message": "请运行：pip3 install tushare pandas -U"}))
    sys.exit(1)

# ETF 标的配置（Tushare 格式）
ETF_CONFIG = {
    "159915.SZ": {"name": "创业板 ETF", "issuer": "易方达"},
    "159901.SZ": {"name": "深证 100ETF", "issuer": "易方达"},
    "510300.SH": {"name": "沪深 300ETF", "issuer": "华泰柏瑞"},
    "159919.SZ": {"name": "沪深 300ETF", "issuer": "嘉实"},
    "510050.SH": {"name": "上证 50ETF", "issuer": "华夏"},
    "588080.SH": {"name": "科创 50ETF", "issuer": "易方达"},
    "588000.SH": {"name": "科创 50ETF", "issuer": "华夏"},
    "510500.SH": {"name": "中证 500ETF", "issuer": "南方"},
    "159922.SZ": {"name": "中证 500ETF", "issuer": "嘉实"},
}

# Tushare Token（需要用户自行注册获取）
# 注册：https://tushare.pro/
# 登录后在个人中心获取 Token
TUSHARE_TOKEN = os.environ.get("TUSHARE_TOKEN", "")


def setup_tushare():
    """初始化 Tushare"""
    if not TUSHARE_TOKEN:
        print("⚠️  未设置 TUSHARE_TOKEN 环境变量")
        print("")
        print("获取 Token 步骤:")
        print("1. 访问 https://tushare.pro/ 注册账号")
        print("2. 登录后进入个人中心")
        print("3. 复制接口 Token")
        print("4. 设置环境变量:")
        print("   export TUSHARE_TOKEN='your_token_here'")
        print("")
        print("或者在代码中直接设置:")
        print("   TUSHARE_TOKEN = 'your_token_here'")
        print("")
        return False
    
    ts.set_token(TUSHARE_TOKEN)
    return True


def get_etf_daily_data(ts_code: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
    """
    获取 ETF 日线数据
    
    Args:
        ts_code: Tushare 格式代码（如 159915.SZ）
        start_date: 开始日期（YYYYMMDD）
        end_date: 结束日期（YYYYMMDD）
    
    Returns:
        DataFrame 包含日线数据
    """
    try:
        # 默认获取最近 30 天数据
        if end_date is None:
            end_date = datetime.now().strftime('%Y%m%d')
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
        
        # 获取 ETF 日线数据
        df = ts.pro_api().fund_daily(
            ts_code=ts_code,
            start_date=start_date,
            end_date=end_date
        )
        
        if df is not None and len(df) > 0:
            # 添加发行人信息
            df['发行人'] = ETF_CONFIG.get(ts_code, {}).get('issuer', '未知')
            return df
        
        return None
        
    except Exception as e:
        print(f"获取数据失败 [{ts_code}]: {str(e)}", file=sys.stderr)
        return None


def save_to_csv(df: pd.DataFrame, ts_code: str, output_dir: str = None) -> str:
    """保存为 CSV 文件"""
    if df is None or len(df) == 0:
        return None
    
    if output_dir is None:
        output_dir = Path.home() / "etf_data_tushare"
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    code = ts_code.split('.')[0]
    name = ETF_CONFIG.get(ts_code, {}).get('name', 'unknown').replace(' ', '_')
    filename = f"{code}_{name}_{timestamp}.csv"
    filepath = output_dir / filename
    
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    return str(filepath)


def collect_all_etfs(output_dir: str = None) -> dict:
    """采集所有 ETF 数据"""
    results = {
        "timestamp": datetime.now().isoformat(),
        "success": [],
        "failed": [],
        "files": []
    }
    
    print("=" * 70)
    print("ETF 数据自动采集程序 - Tushare 版本")
    print(f"开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    if not setup_tushare():
        print("❌ 无法初始化 Tushare，请设置 Token")
        return results
    
    # 测试连接
    try:
        pro = ts.pro_api()
        print("✓ Tushare 连接成功")
        print("")
    except Exception as e:
        print(f"❌ Tushare 连接失败：{str(e)}")
        return results
    
    for idx, (ts_code, config) in enumerate(ETF_CONFIG.items(), 1):
        print(f"\n[{idx}/{len(ETF_CONFIG)}] {ts_code} - {config['name']} ({config['issuer']})")
        
        try:
            df = get_etf_daily_data(ts_code)
            
            if df is not None and len(df) > 0:
                filepath = save_to_csv(df, ts_code, output_dir)
                
                if filepath:
                    results["success"].append(ts_code)
                    results["files"].append(filepath)
                    print(f"  ✓ 已保存：{filepath}")
                    print(f"  数据行数：{len(df)}")
                else:
                    results["failed"].append({"code": ts_code, "reason": "保存失败"})
            else:
                results["failed"].append({"code": ts_code, "reason": "无数据"})
                
        except Exception as e:
            results["failed"].append({"code": ts_code, "reason": str(e)})
            print(f"  ✗ 错误：{str(e)[:80]}")
    
    print("\n" + "=" * 70)
    print(f"采集完成：成功 {len(results['success'])}/{len(ETF_CONFIG)}")
    print("=" * 70)
    
    return results


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='ETF 数据自动采集程序 - Tushare 版本')
    parser.add_argument('-o', '--output', type=str, help='输出目录')
    parser.add_argument('-c', '--code', type=str, help='指定 ETF 代码（如 159915.SZ）')
    parser.add_argument('--list', action='store_true', help='列出支持的 ETF')
    parser.add_argument('--token', type=str, help='设置 Tushare Token')
    
    args = parser.parse_args()
    
    # 设置 Token
    if args.token:
        os.environ["TUSHARE_TOKEN"] = args.token
        print(f"✓ Token 已设置")
        return
    
    # 列出 ETF
    if args.list:
        print("支持的 ETF 标的:")
        print("-" * 70)
        print(f"{'代码':<15} {'名称':<15} {'发行人':<15}")
        print("-" * 70)
        for code, config in ETF_CONFIG.items():
            print(f"{code:<15} {config['name']:<15} {config['issuer']:<15}")
        print("-" * 70)
        return
    
    # 采集单个 ETF
    if args.code:
        # 自动补充交易所后缀
        ts_code = args.code
        if '.' not in ts_code:
            if ts_code.startswith('5') or ts_code.startswith('6'):
                ts_code += '.SH'
            else:
                ts_code += '.SZ'
        
        if ts_code not in ETF_CONFIG:
            print(f"错误：不支持的 ETF 代码 '{ts_code}'")
            return
        
        if not setup_tushare():
            return
        
        df = get_etf_daily_data(ts_code)
        if df is not None and len(df) > 0:
            filepath = save_to_csv(df, ts_code, args.output)
            print(f"\n成功保存：{filepath}")
            print(f"数据行数：{len(df)}")
        else:
            print(f"\n采集失败：{ts_code}")
        return
    
    # 采集所有 ETF
    collect_all_etfs(args.output)


if __name__ == "__main__":
    main()
