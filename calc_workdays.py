"""
计算从 2026.2.10 开始到今天(2026.4.13)的工作日数，
以及从 2026.2.10 开始第60个工作日是哪天。
考虑中国2026年法定节假日和调休，并扣除6天请假。
"""

from datetime import date, timedelta

# ========== 2026年中国法定节假日（放假日期，含周末调休） ==========
# 数据来源：国务院办公厅关于2026年部分节假日安排的通知
HOLIDAYS = {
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
    date(2026, 1, 4),   # 元旦调休，周日上班
    date(2026, 2, 14),  # 春节调休，周六上班
    date(2026, 2, 28),  # 春节调休，周六上班
    date(2026, 5, 9),   # 劳动节调休，周六上班
    date(2026, 9, 20),  # 国庆调休，周日上班
    date(2026, 10, 10), # 国庆调休，周六上班
}


def is_workday(day):
    """判断某天是否为工作日（考虑法定节假日和调休）"""
    if day in HOLIDAYS:
        return False
    if day in WORKDAY_OVERRIDES:
        return True
    # 周一到周五为工作日
    return day.weekday() < 5


def main():
    start_date = date(2026, 2, 10)
    today = date(2026, 4, 13)
    leave_days = 6  # 请假天数

    # ====== 第一部分：计算从 2.10 到今天经过的工作日 ======
    workday_count = 0
    current = start_date
    workday_list = []
    while current <= today:
        if is_workday(current):
            workday_count += 1
            workday_list.append(current)
        current += timedelta(days=1)

    actual_workdays = workday_count - leave_days

    print("=" * 60)
    print(f"起始日期: {start_date} (周{start_date.isoweekday()})")
    print(f"今天日期: {today} (周{today.isoweekday()})")
    print(f"期间总工作日(不含请假): {workday_count} 天")
    print(f"请假天数: {leave_days} 天")
    print(f"实际出勤工作日: {actual_workdays} 天")
    print("=" * 60)

    # ====== 第二部分：找到第60个工作日是哪天 ======
    # 60个工作日不包含请假的6天，所以实际需要找第 60+6=66 个工作日
    target_workdays = 60 + leave_days
    workday_counter = 0
    current = start_date
    while True:
        if is_workday(current):
            workday_counter += 1
            if workday_counter == target_workdays:
                break
        current += timedelta(days=1)

    target_date = current
    weekday_names = ["一", "二", "三", "四", "五", "六", "日"]
    print(f"\n从 {start_date} 开始，第 60 个工作日（扣除6天请假后）:")
    print(f"  → {target_date} (周{weekday_names[target_date.weekday()]})")
    print("=" * 60)

    # ====== 附加：列出期间的节假日明细 ======
    print("\n期间涉及的法定假日:")
    for day in sorted(HOLIDAYS):
        if start_date <= day <= target_date:
            wd = weekday_names[day.weekday()]
            print(f"  {day} (周{wd})")

    print("\n期间涉及的调休上班日:")
    for day in sorted(WORKDAY_OVERRIDES):
        if start_date <= day <= target_date:
            wd = weekday_names[day.weekday()]
            print(f"  {day} (周{wd})")


if __name__ == "__main__":
    main()
