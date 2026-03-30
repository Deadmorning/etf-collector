#!/usr/bin/env python3
"""
ETF 分钟线数据自动采集程序
使用 akshare 的 stock_zh_a_minute 接口（新浪数据源）

支持：
- 1 分钟、5 分钟、15 分钟、30 分钟、60 分钟数据
- 9 个主流 ETF 标的
- 自动存储为 CSV 文件

作者：Airxia
创建时间：2026-03-30
版本：2.0.0 (分钟线版)
"""

import sys
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
import time

try:
    import akshare as ak
    import pandas as pd
except ImportError:
    print(json.dumps({"error": "缺少依赖", "message": "请运行：pip3 install akshare pandas -U"}))
    sys.exit(1)


# ETF 标的配置
ETF_CONFIG = {
    "159915": {"name": "创业板 ETF", "exchange": "SZSE", "issuer": "易方达"},
    "159901": {"name": "深证 100ETF", "exchange": "SZSE", "issuer": "易方达"},
    "510300": {"name": "沪深 300ETF", "exchange": "SSE", "issuer": "华泰柏瑞"},
    "159919": {"name": "沪深 300ETF", "exchange": "SZSE", "issuer": "嘉实"},
    "510050": {"name": "上证 50ETF", "exchange": "SSE", "issuer": "华夏"},
    "588080": {"name": "科创 50ETF", "exchange": "SSE", "issuer": "易方达"},
    "588000": {"name": "科创 50ETF", "exchange": "SSE", "issuer": "华夏"},
    "510500": {"name": "中证 500ETF", "exchange": "SSE", "issuer": "南方"},
    "159922": {"name": "中证 500ETF", "exchange": "SZSE", "issuer": "嘉实"},
}

# 支持的分钟周期
SUPPORTED_PERIODS = {
    "1": "1 分钟",
    "5": "5 分钟",
    "15": "15 分钟",
    "30": "30 分钟",
    "60": "60 分钟"
}


def get_etf_minute_data(code: str, period: str = "1", retry: int = 3) -> pd.DataFrame:
    """
    获取 ETF 分钟线数据
    
    Args:
        code: ETF 代码（6 位数字）
        period: 分钟周期 ('1', '5', '15', '30', '60')
        retry: 重试次数
    
    Returns:
        DataFrame 包含分钟线数据
    """
    # 确定交易所前缀
    if code.startswith("6") or code.startswith("5"):
        prefix = "sh"
    else:
        prefix = "sz"
    
    full_symbol = f"{prefix}{code}"
    
    for attempt in range(retry):
        try:
            print(f"  获取 {period} 分钟数据... (尝试 {attempt + 1}/{retry})")
            
            # 使用 stock_zh_a_minute 接口
            df = ak.stock_zh_a_minute(
                symbol=full_symbol,
                period=period,
                adjust="qfq"  # 前复权
            )
            
            if df is not None and len(df) > 0:
                print(f"  ✓ 成功获取 {len(df)} 条数据")
                
                # 添加标的信息
                result = df.copy()
                result['代码'] = code
                result['名称'] = ETF_CONFIG.get(code, {}).get('name', '未知')
                result['交易所'] = ETF_CONFIG.get(code, {}).get('exchange', '未知')
                result['发行人'] = ETF_CONFIG.get(code, {}).get('issuer', '未知')
                result['周期'] = f"{period}分钟"
                
                return result
            
        except Exception as e:
            error_msg = str(e)
            if attempt < retry - 1:
                wait_time = 2 ** attempt
                print(f"  请求失败：{error_msg[:80]}")
                print(f"  {wait_time}秒后重试...")
                time.sleep(wait_time)
            else:
                print(f"  ✗ 获取失败：{error_msg[:100]}")
                return None
    
    return None


def save_to_csv(df: pd.DataFrame, code: str, period: str, output_dir: str = None) -> str:
    """
    将数据保存为 CSV 文件
    
    Args:
        df: 数据 DataFrame
        code: ETF 代码
        period: 分钟周期
        output_dir: 输出目录
    
    Returns:
        保存的文件路径
    """
    if df is None or len(df) == 0:
        return None
    
    if output_dir is None:
        output_dir = Path.home() / "etf_data_minute"
    else:
        output_dir = Path(output_dir)
    
    # 创建子目录（按周期分类）
    period_dir = output_dir / f"{period}min"
    period_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    name = ETF_CONFIG.get(code, {}).get('name', 'unknown').replace(' ', '_')
    filename = f"{code}_{name}_{period}min_{timestamp}.csv"
    filepath = period_dir / filename
    
    # 保存为 CSV
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    return str(filepath)


def collect_all_etfs(period: str = "1", output_dir: str = None) -> dict:
    """
    采集所有 ETF 的分钟线数据
    
    Args:
        period: 分钟周期
        output_dir: 输出目录
    
    Returns:
        采集结果字典
    """
    results = {
        "timestamp": datetime.now().isoformat(),
        "period": period,
        "success": [],
        "failed": [],
        "files": []
    }
    
    print("=" * 70)
    print("ETF 分钟线数据自动采集程序 v2.0.0")
    print(f"开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"数据周期：{SUPPORTED_PERIODS.get(period, period)}")
    print(f"标的数量：{len(ETF_CONFIG)}")
    print("=" * 70)
    
    for idx, (code, config) in enumerate(ETF_CONFIG.items(), 1):
        print(f"\n[{idx}/{len(ETF_CONFIG)}] {code} - {config['name']}")
        
        try:
            # 获取数据
            df = get_etf_minute_data(code, period)
            
            if df is not None and len(df) > 0:
                # 保存文件
                filepath = save_to_csv(df, code, period, output_dir)
                
                if filepath:
                    results["success"].append(code)
                    results["files"].append(filepath)
                    print(f"  ✓ 已保存：{filepath}")
                else:
                    results["failed"].append({"code": code, "reason": "保存失败"})
            else:
                results["failed"].append({"code": code, "reason": "无数据"})
                
        except Exception as e:
            results["failed"].append({"code": code, "reason": str(e)})
            print(f"  ✗ 错误：{str(e)[:80]}")
        
        # 避免请求过快，每个标的间隔 1 秒
        if idx < len(ETF_CONFIG):
            time.sleep(1)
    
    # 汇总报告
    print("\n" + "=" * 70)
    print("采集完成")
    print(f"成功：{len(results['success'])}/{len(ETF_CONFIG)}")
    
    if results["failed"]:
        print(f"失败：{len(results['failed'])}")
        for item in results["failed"]:
            print(f"  - {item['code']}: {item['reason']}")
    
    print(f"输出目录：{output_dir or '~/etf_data_minute/'}")
    print("=" * 70)
    
    return results


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ETF 分钟线数据自动采集程序',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                          # 采集所有 ETF 的 1 分钟数据
  %(prog)s -p 5                     # 采集 5 分钟数据
  %(prog)s -c 159915 -p 1           # 采集单个 ETF 的 1 分钟数据
  %(prog)s --list                   # 列出支持的 ETF
  %(prog)s --periods                # 列出支持的周期
        """
    )
    
    parser.add_argument('-p', '--period', type=str, default='1',
                        help='分钟周期 (1, 5, 15, 30, 60)，默认：1')
    parser.add_argument('-o', '--output', type=str, help='输出目录')
    parser.add_argument('-c', '--code', type=str, help='指定 ETF 代码')
    parser.add_argument('--list', action='store_true', help='列出支持的 ETF')
    parser.add_argument('--periods', action='store_true', help='列出支持的周期')
    parser.add_argument('--json', action='store_true', help='JSON 格式输出')
    
    args = parser.parse_args()
    
    # 列出支持的周期
    if args.periods:
        print("支持的分钟周期:")
        print("-" * 40)
        for p, desc in SUPPORTED_PERIODS.items():
            print(f"  {p} → {desc}")
        print("-" * 40)
        return
    
    # 列出支持的 ETF
    if args.list:
        print("支持的 ETF 标的:")
        print("-" * 80)
        print(f"{'代码':<10} {'名称':<15} {'交易所':<10} {'发行人':<15}")
        print("-" * 80)
        for code, config in ETF_CONFIG.items():
            print(f"{code:<10} {config['name']:<15} {config['exchange']:<10} {config['issuer']:<15}")
        print("-" * 80)
        return
    
    # 验证周期
    if args.period not in SUPPORTED_PERIODS:
        print(f"错误：不支持的周期 '{args.period}'")
        print("使用 --periods 查看支持的周期")
        sys.exit(1)
    
    # 采集单个 ETF
    if args.code:
        if args.code not in ETF_CONFIG:
            print(f"错误：不支持的 ETF 代码 '{args.code}'")
            print("使用 --list 查看支持的标的")
            sys.exit(1)
        
        print(f"采集单个 ETF: {args.code} - {ETF_CONFIG[args.code]['name']}")
        print(f"数据周期：{SUPPORTED_PERIODS[args.period]}")
        
        df = get_etf_minute_data(args.code, args.period)
        
        if df is not None and len(df) > 0:
            filepath = save_to_csv(df, args.code, args.period, args.output)
            result = {
                "timestamp": datetime.now().isoformat(),
                "code": args.code,
                "period": args.period,
                "success": True,
                "file": filepath,
                "rows": len(df)
            }
            
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"\n成功保存：{filepath}")
                print(f"数据行数：{len(df)}")
        else:
            result = {
                "timestamp": datetime.now().isoformat(),
                "code": args.code,
                "period": args.period,
                "success": False,
                "error": "无数据"
            }
            
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"\n采集失败：{args.code}")
            sys.exit(1)
        return
    
    # 采集所有 ETF
    results = collect_all_etfs(args.period, args.output)
    
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
