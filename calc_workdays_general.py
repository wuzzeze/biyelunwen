"""
通用工作日计算脚本
==================

功能：给定起始日期和目标工作日数（默认 66 天），计算到哪一天才够指定的工作日数。
说明：按中国官方节假日标准（国务院办公厅通知）计算，包含法定假日和调休上班日。

用法：
    python calc_workdays_general.py                      # 使用默认值（今天起算，66个工作日）
    python calc_workdays_general.py 2026-05-06           # 指定起始日期
    python calc_workdays_general.py 2026-05-06 66        # 指定起始日期和目标工作日数
    python calc_workdays_general.py 2026-05-06 66 --include-start
                                                          # 把起始日当天也计入工作日（默认不计入）
"""

import argparse
import sys
from datetime import date, datetime, timedelta

# ========== 中国法定节假日（含周末调休补的休假日） ==========
# 数据来源：国务院办公厅关于部分节假日安排的通知
HOLIDAYS = {
    # ===== 2024 年 =====
    # 元旦
    date(2024, 1, 1),
    # 春节：2月10日-17日
    date(2024, 2, 10), date(2024, 2, 11), date(2024, 2, 12),
    date(2024, 2, 13), date(2024, 2, 14), date(2024, 2, 15),
    date(2024, 2, 16), date(2024, 2, 17),
    # 清明节：4月4日-6日
    date(2024, 4, 4), date(2024, 4, 5), date(2024, 4, 6),
    # 劳动节：5月1日-5日
    date(2024, 5, 1), date(2024, 5, 2), date(2024, 5, 3),
    date(2024, 5, 4), date(2024, 5, 5),
    # 端午节：6月10日
    date(2024, 6, 8), date(2024, 6, 9), date(2024, 6, 10),
    # 中秋节：9月15日-17日
    date(2024, 9, 15), date(2024, 9, 16), date(2024, 9, 17),
    # 国庆节：10月1日-7日
    date(2024, 10, 1), date(2024, 10, 2), date(2024, 10, 3),
    date(2024, 10, 4), date(2024, 10, 5), date(2024, 10, 6),
    date(2024, 10, 7),

    # ===== 2025 年 =====
    # 元旦：1月1日
    date(2025, 1, 1),
    # 春节：1月28日-2月4日
    date(2025, 1, 28), date(2025, 1, 29), date(2025, 1, 30),
    date(2025, 1, 31), date(2025, 2, 1), date(2025, 2, 2),
    date(2025, 2, 3), date(2025, 2, 4),
    # 清明节：4月4日-6日
    date(2025, 4, 4), date(2025, 4, 5), date(2025, 4, 6),
    # 劳动节：5月1日-5日
    date(2025, 5, 1), date(2025, 5, 2), date(2025, 5, 3),
    date(2025, 5, 4), date(2025, 5, 5),
    # 端午节：5月31日-6月2日
    date(2025, 5, 31), date(2025, 6, 1), date(2025, 6, 2),
    # 国庆节+中秋节：10月1日-8日
    date(2025, 10, 1), date(2025, 10, 2), date(2025, 10, 3),
    date(2025, 10, 4), date(2025, 10, 5), date(2025, 10, 6),
    date(2025, 10, 7), date(2025, 10, 8),

    # ===== 2026 年 =====
    # 元旦：1月1日-3日
    date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3),
    # 春节：2月15日-23日
    date(2026, 2, 15), date(2026, 2, 16), date(2026, 2, 17),
    date(2026, 2, 18), date(2026, 2, 19), date(2026, 2, 20),
    date(2026, 2, 21), date(2026, 2, 22), date(2026, 2, 23),
    # 清明节：4月4日-6日
    date(2026, 4, 4), date(2026, 4, 5), date(2026, 4, 6),
    # 劳动节：5月1日-5日
    date(2026, 5, 1), date(2026, 5, 2), date(2026, 5, 3),
    date(2026, 5, 4), date(2026, 5, 5),
    # 端午节：6月19日-21日
    date(2026, 6, 19), date(2026, 6, 20), date(2026, 6, 21),
    # 中秋节：9月25日-27日
    date(2026, 9, 25), date(2026, 9, 26), date(2026, 9, 27),
    # 国庆节：10月1日-7日
    date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 3),
    date(2026, 10, 4), date(2026, 10, 5), date(2026, 10, 6),
    date(2026, 10, 7),
}

# ========== 调休上班日（周末但需要上班） ==========
WORKDAY_OVERRIDES = {
    # ===== 2024 年 =====
    date(2024, 2, 4),   # 春节调休
    date(2024, 2, 18),  # 春节调休
    date(2024, 4, 7),   # 清明调休
    date(2024, 4, 28),  # 劳动节调休
    date(2024, 5, 11),  # 劳动节调休
    date(2024, 9, 14),  # 中秋调休
    date(2024, 9, 29),  # 国庆调休
    date(2024, 10, 12), # 国庆调休

    # ===== 2025 年 =====
    date(2025, 1, 26),  # 春节调休
    date(2025, 2, 8),   # 春节调休
    date(2025, 4, 27),  # 劳动节调休
    date(2025, 9, 28),  # 国庆调休
    date(2025, 10, 11), # 国庆调休

    # ===== 2026 年 =====
    date(2026, 1, 4),   # 元旦调休
    date(2026, 2, 14),  # 春节调休
    date(2026, 2, 28),  # 春节调休
    date(2026, 5, 9),   # 劳动节调休
    date(2026, 9, 20),  # 中秋调休
    date(2026, 10, 10), # 国庆调休
}

WEEKDAY_NAMES = ["一", "二", "三", "四", "五", "六", "日"]


def is_workday(day):
    """判断某天是否为工作日（考虑法定节假日和调休）"""
    if day in HOLIDAYS:
        return False
    if day in WORKDAY_OVERRIDES:
        return True
    return day.weekday() < 5


def parse_date(s):
    """解析日期字符串，支持 YYYY-MM-DD / YYYY/MM/DD / YYYYMMDD"""
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise argparse.ArgumentTypeError(
        f"无法解析日期: {s}（支持格式：YYYY-MM-DD / YYYY/MM/DD / YYYYMMDD / YYYY.MM.DD）"
    )


def find_nth_workday(start_date, n, include_start=False):
    """
    从 start_date 开始查找第 n 个工作日。

    Args:
        start_date: 起始日期
        n: 目标工作日数
        include_start: 是否将起始日当天计入。默认 False（从次日开始数）。

    Returns:
        (target_date, workday_dates_list)
    """
    if n <= 0:
        raise ValueError("目标工作日数必须为正整数")

    workday_dates = []
    current = start_date if include_start else start_date + timedelta(days=1)

    while len(workday_dates) < n:
        if is_workday(current):
            workday_dates.append(current)
        current += timedelta(days=1)

    return workday_dates[-1], workday_dates


def main():
    parser = argparse.ArgumentParser(
        description="计算从指定日期起，到第 N 个工作日是哪一天（按中国官方节假日标准）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "start", nargs="?", type=parse_date, default=date.today(),
        help="起始日期（默认：今天）",
    )
    parser.add_argument(
        "n", nargs="?", type=int, default=66,
        help="目标工作日数（默认：66）",
    )
    parser.add_argument(
        "--include-start", action="store_true",
        help="将起始日当天计入工作日（默认不计入，从次日开始数）",
    )
    parser.add_argument(
        "--list", action="store_true",
        help="列出每一个工作日的具体日期",
    )

    args = parser.parse_args()

    start_date = args.start
    n = args.n

    target_date, workday_dates = find_nth_workday(
        start_date, n, include_start=args.include_start
    )

    span_days = (target_date - start_date).days + 1
    holidays_in_span = sorted(d for d in HOLIDAYS if start_date <= d <= target_date)
    overrides_in_span = sorted(d for d in WORKDAY_OVERRIDES if start_date <= d <= target_date)

    print("=" * 60)
    print(f"起始日期      : {start_date} (周{WEEKDAY_NAMES[start_date.weekday()]})")
    print(f"目标工作日数  : {n}")
    print(f"是否含起始日  : {'是' if args.include_start else '否'}")
    print("-" * 60)
    print(f"第 {n} 个工作日  : {target_date} (周{WEEKDAY_NAMES[target_date.weekday()]})")
    print(f"跨越自然天数  : {span_days} 天")
    print("=" * 60)

    if holidays_in_span:
        print("\n期间法定假日:")
        for d in holidays_in_span:
            print(f"  {d} (周{WEEKDAY_NAMES[d.weekday()]})")

    if overrides_in_span:
        print("\n期间调休上班日:")
        for d in overrides_in_span:
            print(f"  {d} (周{WEEKDAY_NAMES[d.weekday()]})")

    if args.list:
        print("\n全部工作日明细:")
        for i, d in enumerate(workday_dates, 1):
            print(f"  第{i:>3}个: {d} (周{WEEKDAY_NAMES[d.weekday()]})")


if __name__ == "__main__":
    main()
