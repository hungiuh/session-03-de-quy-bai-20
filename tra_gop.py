"""Đếm số phương án trả góp cho tính năng "Ví Trả Sau" của MoMo."""


from functools import lru_cache


def count_plans_slow(amount):
    """Có sẵn. Bản cũ đang chạy trên máy chủ: số cách trả hết amount triệu, mỗi kỳ trả 1, 2 hoặc 3 triệu, thứ tự các kỳ có ý nghĩa."""
    if amount < 0:
        return 0
    if amount == 0:
        return 1
    return count_plans_slow(amount - 1) + count_plans_slow(amount - 2) + count_plans_slow(amount - 3)


def count_plans(amount):
    """Cùng kết quả với count_plans_slow, nhanh và chịu được amount tới 3.000."""
    if amount < 0:
        return 0

    plans = [0] * (amount + 1)
    plans[0] = 1
    for i in range(1, amount + 1):
        if i >= 1:
            plans[i] += plans[i - 1]
        if i >= 2:
            plans[i] += plans[i - 2]
        if i >= 3:
            plans[i] += plans[i - 3]
    return plans[amount]


def count_plans_limited(amount, max_terms):
    """Số cách trả hết amount triệu trong không quá max_terms kỳ (mỗi kỳ 1, 2 hoặc 3 triệu)."""
    if amount == 0:
        return 1 if max_terms >= 0 else 0
    if amount < 0 or max_terms <= 0:
        return 0

    exact = [0] * (amount + 1)
    exact[0] = 1
    total = 0

    for _ in range(1, max_terms + 1):
        next_exact = [0] * (amount + 1)
        for i in range(amount + 1):
            if i >= 1:
                next_exact[i] += exact[i - 1]
            if i >= 2:
                next_exact[i] += exact[i - 2]
            if i >= 3:
                next_exact[i] += exact[i - 3]
        exact = next_exact
        total += exact[amount]
    return total

def plan_report(amounts, max_terms):
    """List dòng báo cáo cho từng khoản vay (triệu đồng)."""
    lines = []
    for amount in amounts:
        if amount <= 0:
            lines.append(f"Khoản {amount} triệu: số tiền không hợp lệ.")
        elif max_terms <= 0:
            lines.append(f"Khoản {amount} triệu: số kỳ tối đa không hợp lệ.")
        else:
            lines.append(
                f"Khoản {amount} triệu: {count_plans(amount)} cách trả, "
                f"{count_plans_limited(amount, max_terms)} cách trong tối đa {max_terms} kỳ."
            )
    return lines


if __name__ == "__main__":
    for line in plan_report([1, 3, 5, 10, 0, -2], 3):
        print(line)
    print(plan_report([4], 0)[0])
    print("Khoản 30 triệu:", count_plans(30), "cách")
    print("Khoản 3.000 triệu có", len(str(count_plans(3000))), "chữ số")
