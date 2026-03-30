#!/usr/bin/env python3
"""
ETF 历史分钟线数据采集 - 按天存储
获取指定 ETF 在指定月份的所有交易日分钟线数据，每天保存为一个 CSV 文件

目标：创业板 ETF 159915
时间：2026 年 3 月
数据源：akshare stock_zh_a_minute
"""

import sys
import os
from datetime import datetime, timedelta
from pathlib import Path
import time

try:
    import akshare as ak
    import pandas as pd
except ImportError:
    print("❌ 缺少依赖，请运行：pip3 install akshare pandas -U")
    sys.exit(1)


# ETF 配置
ETF_CODE = "159915"
ETF_NAME = "创业板_ETF"
EXCHANGE = "SZSE"
ISSUER = "易方达"

# 时间范围
TARGET_YEAR = 2026
TARGET_MONTH = 3

# 输出目录
OUTPUT_DIR = Path.home() / f"etf_data_historical/{ETF_CODE}/{TARGET_YEAR}{TARGET_MONTH:02d}"


def get_trading_days(year: int, month: int) -> list:
    """
    获取指定年月的所有交易日（排除周末）
    
    Returns:
        日期列表 ['20260301', '20260302', ...]
    """
    trading_days = []
    
    # 从月初开始
    start_date = datetime(year, month, 1)
    
    # 计算下个月第一天
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    
    # 遍历每一天
    current = start_date
    while current < next_month:
        # 排除周末（周六=5，周日=6）
        if current.weekday() < 5:
            trading_days.append(current.strftime('%Y%m%d'))
        current += timedelta(days=1)
    
    return trading_days


def get_minute_data_for_date(code: str, date: str, period: str = "1") -> pd.DataFrame:
    """
    获取指定日期的分钟线数据
    
    Args:
        code: ETF 代码
        date: 日期（YYYYMMDD）
        period: 分钟周期（1, 5, 15, 30, 60）
    
    Returns:
        DataFrame 包含该日的分钟线数据
    """
    # 确定交易所前缀
    if code.startswith("6") or code.startswith("5"):
        prefix = "sh"
    else:
        prefix = "sz"
    
    full_symbol = f"{prefix}{code}"
    
    try:
        # 获取分钟数据
        df = ak.stock_zh_a_minute(
            symbol=full_symbol,
            period=period,
            adjust="qfq"
        )
        
        if df is not None and len(df) > 0:
            # 转换时间列为 datetime
            df['day'] = pd.to_datetime(df['day'])
            
            # 筛选指定日期的数据
            target_date = pd.to_datetime(date)
            day_data = df[df['day'].dt.date == target_date.date()].copy()
            
            if len(day_data) > 0:
                # 添加元数据
                day_data['代码'] = code
                day_data['名称'] = ETF_NAME
                day_data['交易所'] = EXCHANGE
                day_data['发行人'] = ISSUER
                day_data['周期'] = f"{period}分钟"
                
                return day_data
        
        return None
        
    except Exception as e:
        print(f"  获取失败：{str(e)[:100]}")
        return None


def save_daily_data(df: pd.DataFrame, code: str, date: str, period: str, output_dir: Path) -> str:
    """
    保存单日数据到 CSV 文件
    
    Args:
        df: 数据 DataFrame
        code: ETF 代码
        date: 日期（YYYYMMDD）
        period: 分钟周期
        output_dir: 输出目录
    
    Returns:
        保存的文件路径
    """
    if df is None or len(df) == 0:
        return None
    
    # 创建目录
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成文件名
    filename = f"{code}_{date}_{period}min.csv"
    filepath = output_dir / filename
    
    # 保存为 CSV
    df.to_csv(filepath, index=False, encoding='utf-8-sig')
    
    return str(filepath)


def collect_historical_minute_data(
    code: str,
    year: int,
    month: int,
    period: str = "1",
    output_dir: Path = None
) -> dict:
    """
    采集历史分钟线数据（按天存储）
    
    Args:
        code: ETF 代码
        year: 年份
        month: 月份
        period: 分钟周期
        output_dir: 输出目录
    
    Returns:
        采集结果字典
    """
    results = {
        "etf_code": code,
        "year": year,
        "month": month,
        "period": period,
        "timestamp": datetime.now().isoformat(),
        "total_days": 0,
        "success_days": [],
        "failed_days": [],
        "files": []
    }
    
    print("=" * 70)
    print("ETF 历史分钟线数据采集")
    print("=" * 70)
    print(f"ETF 代码：{code}")
    print(f"ETF 名称：{ETF_NAME}")
    print(f"时间范围：{year}年{month}月")
    print(f"数据周期：{period}分钟")
    print(f"输出目录：{output_dir}")
    print("=" * 70)
    
    # 获取交易日列表
    trading_days = get_trading_days(year, month)
    results["total_days"] = len(trading_days)
    
    print(f"\n共 {len(trading_days)} 个交易日")
    print(f"交易日列表：{trading_days[:5]}... {trading_days[-5:]}")
    print("-" * 70)
    
    # 逐个交易日采集
    for idx, date in enumerate(trading_days, 1):
        print(f"\n[{idx}/{len(trading_days)}] 采集日期：{date}")
        
        try:
            # 获取数据
            df = get_minute_data_for_date(code, date, period)
            
            if df is not None and len(df) > 0:
                # 保存文件
                filepath = save_daily_data(df, code, date, period, output_dir)
                
                if filepath:
                    results["success_days"].append(date)
                    results["files"].append(filepath)
                    print(f"  ✓ 成功：{len(df)}条数据 → {filepath}")
                else:
                    results["failed_days"].append({"date": date, "reason": "保存失败"})
                    print(f"  ✗ 保存失败")
            else:
                results["failed_days"].append({"date": date, "reason": "无数据"})
                print(f"  ✗ 无数据")
            
        except Exception as e:
            results["failed_days"].append({"date": date, "reason": str(e)})
            print(f"  ✗ 错误：{str(e)[:80]}")
        
        # 避免请求过快，每个交易日间隔 1 秒
        if idx < len(trading_days):
            time.sleep(1)
    
    # 汇总报告
    print("\n" + "=" * 70)
    print("采集完成")
    print("=" * 70)
    print(f"总交易日：{results['total_days']}")
    print(f"成功：{len(results['success_days'])}")
    print(f"失败：{len(results['failed_days'])}")
    
    if results["failed_days"]:
        print("\n失败详情:")
        for item in results["failed_days"]:
            print(f"  - {item['date']}: {item['reason']}")
    
    print(f"\n输出目录：{output_dir}")
    print("=" * 70)
    
    return results


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='ETF 历史分钟线数据采集（按天存储）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                              # 采集 2026 年 3 月的 1 分钟数据
  %(prog)s -y 2026 -m 3                 # 指定年月
  %(prog)s -p 5                         # 采集 5 分钟数据
  %(prog)s -c 510300 -y 2026 -m 2       # 采集其他 ETF
        """
    )
    
    parser.add_argument('-c', '--code', type=str, default=ETF_CODE,
                        help=f'ETF 代码（默认：{ETF_CODE}）')
    parser.add_argument('-y', '--year', type=int, default=TARGET_YEAR,
                        help=f'年份（默认：{TARGET_YEAR}）')
    parser.add_argument('-m', '--month', type=int, default=TARGET_MONTH,
                        help=f'月份（默认：{TARGET_MONTH}）')
    parser.add_argument('-p', '--period', type=str, default='1',
                        help='分钟周期：1, 5, 15, 30, 60（默认：1）')
    parser.add_argument('-o', '--output', type=str,
                        help='输出目录')
    
    args = parser.parse_args()
    
    # 确定输出目录
    if args.output:
        output_dir = Path(args.output)
    else:
        output_dir = Path.home() / f"etf_data_historical/{args.code}/{args.year}{args.month:02d}"
    
    # 开始采集
    results = collect_historical_minute_data(
        code=args.code,
        year=args.year,
        month=args.month,
        period=args.period,
        output_dir=output_dir
    )
    
    # 打印文件列表
    if results["files"]:
        print("\n生成的文件:")
        for f in results["files"][:5]:  # 只显示前 5 个
            print(f"  - {f}")
        if len(results["files"]) > 5:
            print(f"  ... 还有 {len(results['files']) - 5} 个文件")
    
    return results


if __name__ == "__main__":
    main()
