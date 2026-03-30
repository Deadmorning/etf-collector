#!/usr/bin/env python3
"""
ETF 数据自动采集程序
使用 akshare 获取 ETF 日内价格数据，每天收盘后自动存储为 CSV 文件

支持标的：
- 创业板 ETF 159915
- 深证 100ETF 159901
- 沪深 300ETF 510300, 159919
- 上证 50ETF 510050
- 科创 50ETF 588080, 588000
- 中证 500ETF 510500, 159922

作者：Airxia
创建时间：2026-03-30
版本：1.1.0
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


def get_etf_daily_data(code: str, retry: int = 3, timeout: int = 30) -> pd.DataFrame:
    """
    获取 ETF 日线数据（多数据源尝试）
    
    数据源优先级：
    1. fund_etf_spot_em - ETF 实时行情（东方财富）
    2. stock_zh_a_daily - A 股日线数据（新浪）
    3. fund_etf_hist_em - ETF 历史数据（东方财富）
    
    Args:
        code: ETF 代码（6 位数字）
        retry: 重试次数
        timeout: 请求超时时间（秒）
    
    Returns:
        DataFrame 包含日线数据
    """
    # 确定交易所前缀
    if code.startswith("6") or code.startswith("5"):
        prefix = "sh"
        exchange_name = "SSE"
    else:
        prefix = "sz"
        exchange_name = "SZSE"
    
    full_symbol = f"{prefix}{code}"
    
    # 数据源方法列表
    methods = [
        ("fund_etf_spot_em", "ETF 实时行情"),
        ("stock_zh_a_daily", "A 股日线数据"),
        ("fund_etf_hist_em", "ETF 历史数据"),
    ]
    
    for method_name, method_desc in methods:
        print(f"  尝试数据源：{method_desc} ({method_name})")
        
        for attempt in range(retry):
            try:
                if method_name == "fund_etf_spot_em":
                    # 方法 1：ETF 实时行情
                    df = ak.fund_etf_spot_em()
                    if df is not None and len(df) > 0:
                        target = df[df['代码'] == code]
                        if len(target) > 0:
                            print(f"  ✓ 成功获取数据")
                            result = target.copy()
                            result['交易所'] = exchange_name
                            result['发行人'] = ETF_CONFIG.get(code, {}).get('issuer', '未知')
                            return result
                
                elif method_name == "stock_zh_a_daily":
                    # 方法 2：A 股日线数据
                    end_date = datetime.now().strftime('%Y%m%d')
                    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y%m%d')
                    
                    df = ak.stock_zh_a_daily(
                        symbol=full_symbol,
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    if df is not None and len(df) > 0:
                        print(f"  ✓ 成功获取数据")
                        result = df.copy()
                        result['代码'] = code
                        result['名称'] = ETF_CONFIG.get(code, {}).get('name', '未知')
                        result['交易所'] = ETF_CONFIG.get(code, {}).get('exchange', '未知')
                        result['发行人'] = ETF_CONFIG.get(code, {}).get('issuer', '未知')
                        return result
                
                elif method_name == "fund_etf_hist_em":
                    # 方法 3：ETF 历史数据
                    df = ak.fund_etf_hist_em(
                        symbol=code,
                        period="daily",
                        start_date=(datetime.now() - timedelta(days=90)).strftime('%Y%m%d'),
                        end_date=datetime.now().strftime('%Y%m%d'),
                        adjust="qfq"
                    )
                    
                    if df is not None and len(df) > 0:
                        print(f"  ✓ 成功获取数据")
                        result = df.copy()
                        result['代码'] = code
                        result['名称'] = ETF_CONFIG.get(code, {}).get('name', '未知')
                        result['交易所'] = ETF_CONFIG.get(code, {}).get('exchange', '未知')
                        result['发行人'] = ETF_CONFIG.get(code, {}).get('issuer', '未知')
                        return result
                
                # 如果没数据，尝试下一个方法
                break
                
            except Exception as e:
                error_msg = str(e)
                if attempt < retry - 1:
                    wait_time = 2 ** attempt
                    print(f"  请求失败，{wait_time}秒后重试...")
                    time.sleep(wait_time)
                else:
                    print(f"  数据源失败：{error_msg[:80]}")
                    break  # 尝试下一个数据源
    
    print(f"  ✗ 所有数据源均失败")
    return None


def save_to_csv(df: pd.DataFrame, code: str, output_dir: str = None) -> str:
    """
    将数据保存为 CSV 文件
    
    Args:
        df: 数据 DataFrame
        code: ETF 代码
        output_dir: 输出目录，默认为 ~/etf_data/
    
    Returns:
        保存的文件路径
    """
    if df is None or len(df) == 0:
        return None
    
    # 设置输出目录
    if output_dir is None:
        output_dir = Path.home() / "etf_data"
    else:
        output_dir = Path(output_dir)
    
    # 创建目录
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名：代码_名称_日期.csv
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    name = ETF_CONFIG.get(code, {}).get('name', 'unknown').replace(' ', '_')
    filename = f"{code}_{name}_{timestamp}.csv"
    filepath = output_dir / filename
    
    # 保存为 CSV（使用 UTF-8-SIG 以便 Excel 正确识别中文）
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    return str(filepath)


def collect_all_etfs(output_dir: str = None) -> dict:
    """
    采集所有 ETF 数据并保存
    
    Args:
        output_dir: 输出目录
    
    Returns:
        采集结果字典
    """
    results = {
        "timestamp": datetime.now().isoformat(),
        "success": [],
        "failed": [],
        "files": []
    }
    
    print("=" * 70)
    print("ETF 数据自动采集程序 v1.1.0")
    print(f"开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"标的数量：{len(ETF_CONFIG)}")
    print("=" * 70)
    
    for idx, (code, config) in enumerate(ETF_CONFIG.items(), 1):
        print(f"\n[{idx}/{len(ETF_CONFIG)}] {code} - {config['name']} ({config['issuer']})")
        
        try:
            # 获取数据
            df = get_etf_daily_data(code, retry=2, timeout=30)
            
            if df is not None and len(df) > 0:
                # 保存文件
                filepath = save_to_csv(df, code, output_dir)
                
                if filepath:
                    results["success"].append(code)
                    results["files"].append(filepath)
                    print(f"  ✓ 已保存：{filepath}")
                    print(f"  数据行数：{len(df)}")
                else:
                    results["failed"].append({"code": code, "reason": "保存失败"})
                    print(f"  ✗ 保存失败")
            else:
                results["failed"].append({"code": code, "reason": "无数据"})
                
        except Exception as e:
            results["failed"].append({"code": code, "reason": str(e)})
            print(f"  ✗ 错误：{str(e)[:80]}")
    
    # 汇总报告
    print("\n" + "=" * 70)
    print("采集完成")
    print(f"成功：{len(results['success'])}/{len(ETF_CONFIG)}")
    
    if results["failed"]:
        print(f"失败：{len(results['failed'])}")
        for item in results["failed"]:
            print(f"  - {item['code']}: {item['reason']}")
    
    print(f"输出目录：{output_dir or '~/etf_data/'}")
    print("=" * 70)
    
    return results


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ETF 数据自动采集程序',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                          # 采集所有 ETF 数据到默认目录
  %(prog)s -o /path/to/data         # 指定输出目录
  %(prog)s -c 159915                # 只采集指定 ETF
  %(prog)s --list                   # 列出支持的 ETF 标的
  %(prog)s --test                   # 测试网络连接和数据源
        """
    )
    
    parser.add_argument('-o', '--output', type=str, help='输出目录（默认：~/etf_data/）')
    parser.add_argument('-c', '--code', type=str, help='指定 ETF 代码（只采集一个）')
    parser.add_argument('--list', action='store_true', help='列出支持的 ETF 标的')
    parser.add_argument('--json', action='store_true', help='以 JSON 格式输出结果')
    parser.add_argument('--test', action='store_true', help='测试网络连接和数据源')
    
    args = parser.parse_args()
    
    # 测试网络连接
    if args.test:
        print("测试网络连接和数据源...")
        print("-" * 70)
        
        try:
            print(f"akshare 版本：{ak.__version__}")
            print(f"pandas 版本：{pd.__version__}")
            
            print("\n测试数据源连接:")
            print("1. fund_etf_spot_em (东方财富 ETF 行情)...")
            df = ak.fund_etf_spot_em()
            print(f"   ✓ 成功，获取到 {len(df)} 条数据" if df is not None else "   ✗ 失败")
            
        except Exception as e:
            print(f"   ✗ 失败：{str(e)[:100]}")
        
        print("-" * 70)
        print("测试完成")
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
        print(f"共 {len(ETF_CONFIG)} 个标的")
        return
    
    # 采集指定 ETF
    if args.code:
        if args.code not in ETF_CONFIG:
            print(f"错误：不支持的 ETF 代码 '{args.code}'")
            print("使用 --list 查看支持的标的")
            sys.exit(1)
        
        print(f"采集单个 ETF: {args.code} - {ETF_CONFIG[args.code]['name']}")
        df = get_etf_daily_data(args.code)
        
        if df is not None and len(df) > 0:
            filepath = save_to_csv(df, args.code, args.output)
            result = {
                "timestamp": datetime.now().isoformat(),
                "code": args.code,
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
    results = collect_all_etfs(args.output)
    
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
