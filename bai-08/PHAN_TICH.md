# Phân tích và thiết kế: gợi ý combo GrabFood

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem thực đơn** | Không nhập thêm | In từng món: `<mã> \| <tên> \| <giá>` (VD: `CT01 \| Cơm tấm sườn \| 55.000đ`) | Không có |
| **2. Gợi ý combo sát ngân sách** | `budget_text` (`str`): số nguyên `10.000`..`2.000.000` | In `Combo <tổng> (<k> món): <tên_1>, <tên_2>, ...`<br>- **Bẫy 3 (cùng tổng):** chọn ít món hơn; vẫn bằng thì ưu tiên món đứng trước trong thực đơn | - **Bẫy 1 (không món nào vừa ngân sách):** in `Không có món nào vừa ngân sách.`<br>- **Bẫy 5 (ngân sách ngoài `10.000–2.000.000`, chữ, rỗng):** `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000` |
| **3. Đếm số combo trong ngân sách** | `sub_choice` (`"1"` hoặc `"2"`), `budget_text` (`str`) | In `Có <số_combo> combo trong <ngân_sách>.` (không tính combo rỗng) | - **Bẫy 1 & 2 (ngân sách < món rẻ nhất / chỉ vừa 1 món):** đếm trả `0` (không tính tập rỗng) hoặc `1`<br>- **Bẫy 4 (40 món, 200.000đ):** giải pháp 2 chạy xong trong `< 1 giây`<br>- **Bẫy 5 (chọn giải pháp khác `"1"`, `"2"`):** `Lựa chọn không hợp lệ.`<br>- **Bẫy 5 (ngân sách sai):** `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000` |
| **4. Đo so sánh hai giải pháp** | Không nhập thêm | In bảng `số món \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho `n = 16, 18, 20` với ngân sách `150.000đ` | Không có |
| **5. Thoát** | `choice == "5"` | In `Chúc ngon miệng!` và thoát | Không có |
| **Menu chính (chọn sai)** | `choice` (`str`) khác `"1"`..`"5"` | — | - **Bẫy 5:** `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `menu = make_menu()` (7 món mẫu) và trích `prices = [item[2] for item in menu]`.
2. Lặp `while True`:
   - Gọi `show_menu()` để in menu 1..5.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: duyệt `menu` và in `<mã> | <tên> | <giá>`.
   - Nếu `choice == "2"`: đọc `budget_text`, gọi `parse_budget(budget_text)` (lỗi in `Lỗi: <thông báo>`), gọi `best_combo(menu, budget)` và in kết quả (hoặc `Không có món nào vừa ngân sách.`).
   - Nếu `choice == "3"`: in menu phụ `1. Giải pháp 1  2. Giải pháp 2`, đọc `sub_choice`: nếu khác `"1"`, `"2"` thì in `Lựa chọn không hợp lệ.`; ngược lại đọc `budget_text`, gọi `parse_budget`, rồi gọi `count_combos_v1` hoặc `count_combos_v2` và in số combo.
   - Nếu `choice == "4"`: gọi `benchmark((16, 18, 20))` và in bảng so sánh thời gian (ms).
   - Nếu `choice == "5"`: in `Chúc ngon miệng!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp đếm combo

### Giải pháp 1 (cây lời gọi với 3 món)

- **Ý tưởng:** Duyệt đệ quy nhị phân qua từng món (`không chọn` / `chọn`) để sinh toàn bộ $2^n$ tập con. Ở lá (`index == n`), kiểm tra `has_item == True` và `current_sum <= budget` để cộng `1` hoặc `0`.
- **Số tập món được xét với $n$ món:** Đúng $2^n$ tập món (tương ứng $2^n$ lá, tổng $2^{n+1} - 1$ nút trên cây gọi đệ quy), kể cả khi ngân sách rất nhỏ.
- **Mã giả:**
  ```text
  Hàm count_v1(index, sum, has_item):
      Nếu index == n:
          Trả về 1 nếu (has_item và sum <= budget) ngược lại 0
      Trả về count_v1(index + 1, sum, has_item) + count_v1(index + 1, sum + prices[index], True)
  ```
- **Cây lời gọi với 3 món `prices = [25, 15, 5]`, `budget = 20`** (`(idx, sum, has)`):
  ```text
                    (0, 0, F)
             /                    \
        (1, 0, F)              (1, 25, T)
        /        \             /        \
   (2,0,F)    (2,15,T)    (2,25,T)    (2,40,T)
    /   \      /    \      /    \      /    \
  (3,0,F)(3,5,T)(3,15,T)(3,20,T)(3,25,T)(3,30,T)(3,40,T)(3,45,T)
    [0]   [1]    [1]     [1]     [0]     [0]     [0]     [0]   -> Tổng = 3
  ```

### Giải pháp 2 (nhánh được bỏ qua, vì sao vẫn đúng)

- **Ý tưởng:** Tạo bản sao lọc các món có `price <= budget` và sắp xếp tăng dần (`sorted_prices`), tính mảng tổng hậu tố `suffix_sums`, sau đó dùng đệ quy `_count(index, remaining)` (đếm số tập con kể cả tập rỗng có tổng $\le remaining$) kết hợp **cắt tỉa hai chiều** và **ghi nhớ (memoization)** theo trạng thái `(index, remaining)`, cuối cùng trừ `1` cho tập rỗng.
- **Mã giả:**
  ```text
  sorted_prices = sắp_tăng_dần([p trong prices nếu p <= budget])
  Hàm count_v2(index, remaining):
      Nếu index == m hoặc sorted_prices[index] > remaining:
          Trả về 1
      Nếu suffix_sums[index] <= remaining:
          Trả về 2^(m - index)
      Nếu (index, remaining) đã có trong memo:
          Trả về memo[(index, remaining)]
      memo[(index, remaining)] = count_v2(index + 1, remaining) + count_v2(index + 1, remaining - sorted_prices[index])
      Trả về memo[(index, remaining)]
  Kết quả = count_v2(0, budget) - 1
  ```
- **Những nhánh bỏ qua được và vì sao vẫn đúng:**
  1. **Món đắt hơn `budget`:** bất kỳ tập nào chứa món $> budget$ đều có tổng $> budget$ (vì giá không âm), loại trước không làm mất combo hợp lệ nào.
  2. **Nhánh khi `sorted_prices[index] > remaining`:** do mảng đã sắp tăng dần, mọi món từ `index` trở đi đều $> remaining$, nên không thể chọn thêm bất kỳ món nào nữa; tập con hợp lệ duy nhất của phần còn lại là `{}` (trả `1`).
  3. **Nhánh khi `suffix_sums[index] <= remaining`:** tổng toàn bộ phần còn lại cũng $\le remaining$, do đó cả $2^{m - index}$ tập con của phần còn lại chắc chắn đều hợp lệ, không cần rẽ nhánh đệ quy tiếp.
  4. **Các cây con trùng trạng thái `(index, remaining)`:** nhờ `memo`, mỗi cặp `(index, remaining)` chỉ tính đúng 1 lần thay vì lặp lại theo cấp số nhân.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (số đo) | $O(2^n)$, tăng gấp 4 lần mỗi khi thêm 2 món (`6.41 ms` → `25.04 ms` → `100.49 ms`) | Cực nhanh nhờ cắt tỉa & memoization (`0.06 ms` → `0.07 ms` → `0.09 ms`) |
| Bộ nhớ phụ | $O(n)$ cho call stack | $O(n)$ call stack + $O(\text{số trạng thái }(i, \text{rem}))$ cho `memo` |
| Độ sâu đệ quy | $n$ tầng | Tối đa $m \le n$ tầng |
| Độ dễ đọc | Rất đơn giản, ngắn gọn | Phức tạp hơn một chút (cần sắp xếp, `suffix_sums`, `memo`) |
| Phù hợp thực đơn 40 món | Không (xét $2^{40} \approx 10^{12}$ tập, treo chương trình) | Có (40 món, 200.000đ chạy trong vài mili-giây, `< 1 giây`) |

Phiên bản Python, máy đo: Python 3.15.2, CPU Intel64 Family 6 Model 154 Stepping 3 (Windows).

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 16 | 6.41 | 0.06 |
| 18 | 25.04 | 0.07 |
| 20 | 100.49 | 0.09 |

**Lựa chọn và lý do:**
- Chọn **Giải pháp 2** để triển khai cho hệ thống thực tế vì cùng cho kết quả chính xác như Giải pháp 1 nhưng tốc độ nhanh hơn hơn **1.000 lần** ở $n = 20$ và xử lý thực đơn 40 món dưới 1 giây (Giải pháp 1 không thể chạy nổi với 40 món).
