"""Nghiệp vụ gợi ý combo trong ngân sách cho quán Cơm Tấm Phúc Lộc Thọ trên GrabFood.

Thực đơn là list các món [mã món, tên món, giá (đồng)]. Một combo là một tập các món khác nhau (mỗi món nhiều nhất một phần),
không rỗng, tổng giá không vượt ngân sách. Các hàm liệt kê, đếm combo viết bằng ĐỆ QUY.
"""
import timeit

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000], ["CT02", "Cơm tấm sườn bì chả", 69000], ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000], ["CT05", "Chả trứng thêm", 15000], ["CT06", "Nước sâm", 18000], ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [m[:] for m in SAMPLE_MENU]


def make_big_prices(n):
    """Có sẵn. Giá n món giả lập (đồng)."""
    return [5000 + (k * 7919) % 60 * 1000 for k in range(n)]


def money(amount):
    """Có sẵn. 99000 -> "99.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Có sẵn. Ngân sách là số nguyên từ 10.000 đến 2.000.000; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or not 10000 <= int(text) <= 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return int(text)


def count_combos_v1(prices, budget):
    """Giải pháp 1. Số combo (tập món không rỗng) có tổng giá <= budget; prices là list giá. Không làm đổi prices."""
    if budget < 0:
        return 0

    def _count(index, current_sum, has_item):
        if index == len(prices):
            return 1 if (has_item and current_sum <= budget) else 0
        without_item = _count(index + 1, current_sum, has_item)
        with_item = _count(index + 1, current_sum + prices[index], True)
        return without_item + with_item

    return _count(0, 0, False)


def count_combos_v2(prices, budget):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt khi ngân sách nhỏ so với thực đơn;
    40 món, ngân sách 200.000đ trong 1 giây. Không làm đổi prices."""
    if budget < 0:
        return 0

    # Lọc bỏ món vượt ngân sách và sắp tăng dần trên bản sao để cắt tỉa sớm
    sorted_prices = sorted(price for price in prices if price <= budget)
    m = len(sorted_prices)
    if m == 0:
        return 0

    # Tổng hậu tố giúp nhận biết ngay khi toàn bộ phần còn lại đều vừa ngân sách
    suffix_sums = [0] * (m + 1)
    for idx in range(m - 1, -1, -1):
        suffix_sums[idx] = suffix_sums[idx + 1] + sorted_prices[idx]

    memo = {}

    def _count(index, remaining):
        if index == m or sorted_prices[index] > remaining:
            # Không còn món nào chọn thêm được ngoài tập rỗng {}
            return 1
        if suffix_sums[index] <= remaining:
            # Mọi tập con của các món từ index trở đi đều không vượt remaining
            return 1 << (m - index)
        state = (index, remaining)
        if state in memo:
            return memo[state]
        total = _count(index + 1, remaining) + _count(index + 1, remaining - sorted_prices[index])
        memo[state] = total
        return total

    # Trừ 1 để loại bỏ tập rỗng {}
    return _count(0, budget) - 1


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt budget; nhiều combo cùng tổng thì chọn combo ít món hơn,
    vẫn bằng thì chọn combo có món đứng trước trong thực đơn (so lần lượt chỉ số món). Trả về list món theo thứ tự thực đơn,
    hoặc [] nếu không món nào vừa ngân sách. Đệ quy."""
    if budget < 0 or not menu:
        return []

    n = len(menu)
    suffix_sums = [0] * (n + 1)
    for idx in range(n - 1, -1, -1):
        suffix_sums[idx] = suffix_sums[idx + 1] + menu[idx][2]

    best = [None]  # Lưu (score, chosen_indices)

    def _search(index, current_sum, chosen):
        if current_sum > budget:
            return
        # Cắt tỉa nếu dù chọn hết các món còn lại cũng không đạt tổng tốt nhất hiện có
        if best[0] is not None and current_sum + suffix_sums[index] < best[0][0][0]:
            return
        if index == n:
            if not chosen:
                return
            score = (current_sum, -len(chosen), tuple(-idx for idx in chosen))
            if best[0] is None or score > best[0][0]:
                best[0] = (score, chosen)
            return
        _search(index + 1, current_sum + menu[index][2], chosen + (index,))
        _search(index + 1, current_sum, chosen)

    _search(0, 0, ())
    if best[0] is None:
        return []
    return [menu[idx] for idx in best[0][1]]


def benchmark(sizes, budget=150000, number=1):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        prices = make_big_prices(n)
        ms_v1 = timeit.timeit(lambda: count_combos_v1(prices, budget), number=number) * 1000 / number
        ms_v2 = timeit.timeit(lambda: count_combos_v2(prices, budget), number=number) * 1000 / number
        results.append((n, ms_v1, ms_v2))
    return results
