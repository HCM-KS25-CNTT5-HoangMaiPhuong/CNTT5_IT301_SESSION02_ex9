# Phân tích và thiết kế: báo cáo cuối ca The Coffee House

## 1. Input / Output

### Bảng Input / Output theo từng chức năng

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo / xử lý trong các bẫy |
|---|---|---|---|
| **Menu chính** | Lựa chọn chức năng (`str`, từ `"1"` đến `"5"`, bỏ khoảng trắng đầu/cuối) | Điều hướng tới chức năng tương ứng (`1`–`5`) | **Bẫy 5 (nhập sai):** ngoài `"1"`–`"5"` (kể cả chữ, rỗng) → in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại. |
| **1. Ghi đơn mới** (`add_order`, `add_menu`) | `drink_text` (`str`: số thứ tự món `1`–`5`), `cups_text` (`str`: số ly `1`–`20`) | Tự sinh mã `TCH` + 4 chữ số kế tiếp (`next_code`), thêm đơn vào cuối `orders`, in `Đã ghi <mã>: <số ly> ly <tên món>.` | **Bẫy 5 (nhập sai):** `drink_text` không phải số nguyên trong `1..5` → `Lỗi: Món phải là số từ 1 đến 5` (giữ nguyên sổ); `cups_text` không phải số nguyên trong `1..20` → `Lỗi: Số ly phải là số nguyên từ 1 đến 20` (giữ nguyên sổ). Cho phép khoảng trắng thừa như `" 3 "`. |
| **2. Báo cáo cuối ca** (`report_fast`, `report_menu`) | Sổ đơn `orders` (`list[list]`), `top = 3` (`int`) | In 3 dòng:<br>`Tổng: <a> ly, <b> món.`<br>`Bán chạy nhất: <món> (<k> ly).`<br>`3 đơn gần nhất: <mã1>, <mã2>, <mã3>` | **Bẫy 1 (bằng số ly):** lấy món xuất hiện trước trong sổ.<br>**Bẫy 2 (biên):** sổ rỗng → `report_fast` trả `(0, 0, None, 0, [])`, chức năng 2 in `Ca này chưa có đơn nào.`; `top = 0` → `recent = []`; `top > len(orders)` → lấy tất cả đơn theo thứ tự mới nhất trước.<br>**Bẫy 3:** không sửa `orders`. |
| **3. Tra cứu đơn** (`find_order`, `find_menu`) | `code` (`str`: mã đơn cần tìm) | Không phân biệt hoa/thường và bỏ khoảng trắng hai đầu; nếu thấy in `<mã>: <số ly> ly <tên món>.` | Không tìm thấy mã đơn → `find_order` trả `None`, in `Không tìm thấy đơn.` |
| **4. Đo so sánh bản cũ và bản mới** (`benchmark`, `benchmark_menu`) | Không nhập thêm; chạy cố định `SIZES = (5000, 10000, 20000)` trên `make_big_orders(n)`, `top = 3` | In bảng `n \| bản cũ (ms) \| bản mới (ms)` kèm hệ số tăng trưởng `(x...)` so với mốc trước đó | **Bẫy 4:** không gọi `report_slow` cho `n = 200.000`; `report_fast` xử lý 200.000 đơn trong dưới 2 giây. |
| **5. Thoát** | Chọn `"5"` | In `Đã chốt ca. Hẹn gặp lại!` và kết thúc vòng lặp chương trình | Nhận `EOFError` / `KeyboardInterrupt` cũng kết thúc gọn, không văng lỗi. |

### Luồng chương trình (mã giả)

```text
Hàm main():
    orders ← make_orders()            # bản sao 6 đơn mẫu
    Lặp vô hạn:
        show_menu()
        choice ← đọc input("Chọn chức năng (1-5): ").strip()
        Nếu choice == "1":
            in danh sách DRINKS đánh số 1..5
            drink_text ← đọc input("Chọn món: ")
            cups_text  ← đọc input("Số ly: ")
            Thử:
                order ← add_order(orders, drink_text, cups_text)
                in "Đã ghi <mã>: <số ly> ly <tên món>."
            Nếu ValueError as err:
                in "Lỗi: " + str(err)
        Ngược lại nếu choice == "2":
            (total, num_drinks, best, best_cups, recent) ← report_fast(orders, 3)
            Nếu total == 0:
                in "Ca này chưa có đơn nào."
            Ngược lại:
                in tổng ly & số món, món bán chạy nhất, danh sách 3 đơn gần nhất
        Ngược lại nếu choice == "3":
            code ← đọc input("Nhập mã đơn: ")
            order ← find_order(orders, code)
            Nếu order == None: in "Không tìm thấy đơn."
            Ngược lại: in "<mã>: <số ly> ly <tên món>."
        Ngược lại nếu choice == "4":
            rows ← benchmark((5000, 10000, 20000))
            in bảng so sánh thời gian (ms) và tỉ lệ tăng trưởng giữa các mốc n
        Ngược lại nếu choice == "5":
            in "Đã chốt ca. Hẹn gặp lại!"
            thoát vòng lặp
        Ngược lại:
            in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 2. Các đoạn của `report_slow`

Gọi $n = \text{len(orders)}$ là số đơn trong sổ và $d$ là số món khác nhau ($0 \le d \le n$).

| Đoạn | Việc làm | Thao tác list | Số bước theo $n, d$ | Big-O |
|---|---|---|---|---|
| **Đoạn 1** (dòng 27–30) | Thu thập danh sách món duy nhất `drinks` theo thứ tự xuất hiện | Tìm tuyến tính `order[1] not in drinks` ($O(d)$ mỗi đơn) và nối list `drinks = drinks + [order[1]]` ($O(k)$ khi thêm món thứ $k$, phải cấp phát và chép lại cả list) | Tối đa $n \cdot d$ phép so sánh + $\dfrac{d(d+1)}{2}$ phép sao chép | $O(n \cdot d + d^2) = O(n \cdot d)$ |
| **Đoạn 2** (dòng 31–38) | Với mỗi món trong `drinks`, duyệt lại toàn bộ `orders` để cộng tổng số ly và tìm món bán chạy nhất | Vòng lặp lồng nhau duyệt lại toàn bộ `orders` cho từng món trong `drinks` | Đúng $d \cdot n$ lần lặp kiểm tra `order[1] == drink` | $O(n \cdot d)$ |
| **Đoạn 3** (dòng 39–41) | Tính tổng số ly toàn ca `total` | Duyệt tuần tự 1 lượt qua `orders` | $n$ phép cộng | $O(n)$ |
| **Đoạn 4** (dòng 42–46) | Lấy `top` mã đơn gần nhất (mới nhất trước) vào `recent` | `recent.insert(0, order[0])` chèn vào **đầu** list khiến mọi phần tử hiện có phải dịch sang phải 1 vị trí; sau đó `recent.pop()` xóa cuối cho tới khi còn `top` phần tử | $\sum_{k=0}^{n-1} k = \dfrac{n(n-1)}{2}$ lượt dịch phần tử + $\max(0, n - \text{top})$ phép `pop()` | **$O(n^2)$** |

### Đoạn làm bản cũ chậm nhất khi $n$ lớn (phân tích & đo thực nghiệm)

- **Về lý thuyết:** Khi số món $d$ nhỏ/cố định (5 món thực đơn hoặc 30 món trong `make_big_orders`) còn số đơn $n$ tăng lớn, Đoạn 1, 2, 3 đều tăng tuyến tính theo $n$ ($O(n \cdot d)$ hoặc $O(n)$), trong khi **Đoạn 4 (`recent.insert(0, order[0])`) có độ phức tạp bậc hai $O(n^2)$**. Mỗi lần $n$ tăng gấp đôi, số phép dịch chuyển phần tử ở Đoạn 4 tăng gấp **4 lần**.
- **Đo thực nghiệm từng đoạn trên `make_big_orders(n)` ($d = 30, \text{top} = 3$):**

| $n$ | Đoạn 1 (ms) | Đoạn 2 (ms) | Đoạn 3 (ms) | **Đoạn 4 (ms)** | Tổng (ms) | Tỉ trọng Đoạn 4 |
|---:|---:|---:|---:|---:|---:|---:|
| 5.000 | 1,03 | 3,41 | 0,10 | **2,65** | 7,19 | 36,9% |
| 10.000 | 1,43 | 8,83 | 0,24 | **13,90** | 24,40 | 57,0% |
| 20.000 | 5,46 | 22,17 | 0,41 | **52,67** | 80,72 | 65,2% |

→ Kết quả đo xác nhận **Đoạn 4 (`recent.insert(0, order[0])`)** là nguyên nhân chính làm chương trình chậm dần theo quy luật bậc hai khi $n$ lớn (từ 2,65 ms → 13,90 ms → 52,67 ms, tăng gần gấp 4 lần mỗi khi $n$ gấp đôi). Bên cạnh đó, **Đoạn 2** cũng tiêu tốn nhiều thời gian (22,17 ms ở $n = 20.000$) do lặp Python $d \times n = 600.000$ lần qua toàn bộ sổ đơn.

---

## 3. Thiết kế `report_fast`

Để giữ kết quả **giống hệt** `report_slow` và tuân thủ đầy đủ ràng buộc (không gọi `report_slow`, không dùng `insert(0, ...)`, `pop(0)`, nối list bằng `+` trong vòng lặp, không dùng `dict`/`set`, không sửa `orders`), từng đoạn được thiết kế lại như sau:

1. **Gộp Đoạn 1 + Đoạn 2 + Đoạn 3 thành một lượt duyệt duy nhất qua `orders`:**
   - Dùng hai list song song: `drinks = []` (lưu tên món theo thứ tự xuất hiện đầu tiên) và `cups_by_drink = []` (lưu tổng số ly tương ứng cùng chỉ số).
   - Với mỗi `order` trong `orders`:
     - Cộng dồn `total += order[2]`.
     - Tìm chỉ số món bằng `drinks.index(drink)` (chạy ở tầng C của CPython nên rất nhanh với $d$ nhỏ): nếu đã có thì cộng dồn `cups_by_drink[idx] += cups`; nếu ném `ValueError` (món mới) thì thêm cuối bằng `drinks.append(drink)` và `cups_by_drink.append(cups)` — đều $O(1)$ amortized, bỏ hoàn toàn phép nối list `+`.
   - Sau vòng lặp, chỉ cần duyệt 1 lần qua $d$ phần tử của `drinks` và `cups_by_drink` để tìm `best, best_cups`. Dùng điều kiện so sánh chặt `cups_by_drink[idx] > best_cups` giúp đảm bảo khi hai món bằng số ly sẽ giữ nguyên món xuất hiện trước trong sổ (khớp Bẫy 1).
2. **Thay Đoạn 4 (`insert(0)` + `pop()`) bằng duyệt ngược từ cuối sổ với `append`:**
   - Nếu `top <= 0` hoặc `orders` rỗng thì `recent = []` (khớp Bẫy 2).
   - Ngược lại, tính `count = min(top, len(orders))`, duyệt chỉ số `idx` giảm dần từ `len(orders) - 1` về `len(orders) - count` và `recent.append(orders[idx][0])`.
   - Độ phức tạp giảm từ **$O(n^2)$** xuống **$O(\min(n, \text{top}))$** (với `top = 3` chỉ tốn đúng **3 bước** $O(1)$, không phụ thuộc vào $n$!).
3. **Không làm đổi `orders`:** Chỉ đọc phần tử trong `orders`, không gọi bất kỳ thao tác ghi/xóa/đảo tại chỗ nào lên `orders`.

---

## 4. Big-O và số đo

| Bản | Big-O thời gian | Bộ nhớ phụ |
|---|---|---|
| `report_slow` | $O(n^2 + n \cdot d) = O(n^2)$ | $O(n + d) = O(n)$ (vì `recent` tạm chứa cả $n$ mã đơn trước khi `pop`) |
| `report_fast` | $O(n \cdot d + \min(n, \text{top})) = O(n \cdot d)$ *(với $d$ cố định là $O(n)$)* | $O(d + \min(n, \text{top}))$ |

**Phiên bản Python, máy đo:** Python 3.14.5, Windows 11 (10.0.26300), CPU Intel64 Family 6 Model 170 Stepping 4.

Kết quả đo trực tiếp bằng chức năng 4 (`main.py`, `SIZES = (5000, 10000, 20000)`, `top = 3`):

| $n$ | Bản cũ (ms) | Bản mới (ms) |
|---:|---:|---:|
| 5.000 | 10,5 | 0,9 |
| 10.000 | 21,4 (x2,0) | 2,1 (x2,2) |
| 20.000 | 74,7 (x3,5) | 4,2 (x2,0) |

**Nhận xét số đo:**
- Với `report_slow`, khi $n$ tăng gấp đôi từ 10.000 lên 20.000, thời gian tăng **x3,5** (tiến gần hệ số **x4** của $O(n^2)$ do Đoạn 4 áp đảo).
- Với `report_fast`, khi $n$ tăng gấp đôi (5.000 → 10.000 → 20.000), thời gian tăng đều khoảng **x2,0–x2,2**, phản ánh đúng độ phức tạp tuyến tính $O(n)$ khi $d = 30$ không đổi. Ở $n = 20.000$, bản mới nhanh hơn bản cũ gần **18 lần** (4,2 ms so với 74,7 ms), và ở $n = 200.000$ hoàn thành trong khoảng ~0,05 giây (thấp hơn rất nhiều giới hạn 2 giây).

---

## Nghiên cứu mở rộng

### Cách đo thời gian đáng tin trong Python

- **`time.perf_counter()`**: Trả về giá trị đồng hồ đếm hiệu năng cao (độ phân giải thường đạt mức nano-giây), đơn điệu (monotonic — không bị ảnh hưởng khi hệ thống tự chỉnh giờ đồng hồ), rất phù hợp để đo khoảng thời gian ngắn của một đoạn mã.
- **`timeit.repeat(stmt, repeat=5, number=10)`**: Tự động dùng `time.perf_counter()` làm bộ đếm mặc định, **tạm tắt Garbage Collector (GC)** trong khi đo để giảm nhiễu, lặp đoạn mã `number` lần liên tiếp trong mỗi đợt để giảm sai số hàm gọi và độ phân giải đồng hồ, rồi chạy tổng cộng `repeat` đợt độc lập để thu được tập mẫu thời gian.
- **Vì sao nên lấy giá trị nhỏ nhất (`min`) hoặc trung vị (`median`) thay vì một lần đo duy nhất (hoặc trung bình cộng `mean`)?**
  - Một lần đo duy nhất rất dễ rơi đúng lúc hệ điều hành chuyển ngữ cảnh hoặc tiến trình nền chiếm CPU, tạo kết quả sai lệch lớn.
  - Theo tài liệu chính thức của `timeit`, mọi nhiễu từ bên ngoài chương trình đều chỉ có thể làm thời gian đo **chậm đi** (cộng thêm trễ), chứ không thể làm đoạn mã chạy nhanh hơn tốc độ thực của phần cứng; do đó **`min`** phản ánh sát nhất tốc độ thuần của thuật toán khi ít bị nhiễu nhất.
  - Tuy nhiên, nếu một phép đo chịu ảnh hưởng của hiện tượng phân nhánh/bộ nhớ đệm thực tế, **`median` (trung vị)** giúp mô tả mức thời gian điển hình mà vẫn miễn nhiễm với các giá trị ngoại lai (outlier) bị vọt lên cao, tốt hơn nhiều so với trung bình cộng (`mean`).

### Kết quả thực nghiệm trên 50.000 đơn (`nghien_cuu.py`)

| Cách đo | Nhỏ nhất (ms) | Lớn nhất (ms) | Trung vị (ms) |
|---|---:|---:|---:|
| 20 lần `perf_counter` | 10,67 | 22,49 | 13,70 |
| `timeit.repeat(repeat=5, number=10)` *(chia 10 ra ms/lần gọi)* | 12,72 | 15,39 | 13,67 |

*(Các giá trị đo chi tiết từ `python nghien_cuu.py`: 20 lần `perf_counter` dao động từ 10,67 ms đến 22,49 ms; 5 đợt `timeit.repeat` cho 15,39; 13,50; 13,67; 13,83; 12,72 ms/lần gọi.)*

### Giải thích vì sao các lần đo chênh nhau

1. **Lập lịch CPU và tiến trình nền của hệ điều hành:** Windows cùng lúc chạy nhiều tiến trình và ngắt phần cứng (interrupt). Khi một lần đo đơn lẻ bị hệ điều hành tạm dừng luồng Python để nhường nhân CPU cho tiến trình khác, thời gian đo nhảy vọt (ví dụ lên tới 22,49 ms ở phép đo `perf_counter` đơn lẻ).
2. **Garbage Collector (GC) của Python:** Ở phép đo thủ công bằng `perf_counter`, GC vẫn bật nên có thể kích hoạt xen giữa một vài lần chạy. Trong khi đó `timeit.repeat` tạm tắt GC và gộp 10 lần chạy vào mỗi đợt, giúp dải dao động thu hẹp rõ rệt (chỉ từ 12,72 ms đến 15,39 ms) và trung vị ổn định gần như trùng khớp (13,67 ms so với 13,70 ms).
3. **Bộ nhớ đệm CPU (CPU cache) & làm nóng (warm-up):** Lần chạy đầu tiên thường chậm hơn do dữ liệu `orders` chưa nằm gọn trong L1/L2/L3 cache và cơ chế tối ưu động của trình thông dịch chưa ấm lên.
4. **Thay đổi xung nhịp CPU (Dynamic Frequency Scaling / Turbo Boost):** Laptop hiện đại liên tục điều chỉnh xung nhịp nhân CPU tùy tải và nhiệt độ, khiến cùng một đoạn mã chạy ở hai thời điểm cách nhau vài chục mili-giây có thể đạt tốc độ hơi khác nhau.

### Nguồn đã đọc

1. Python Software Foundation — Tài liệu chuẩn thư viện `time` (`time.perf_counter`): <https://docs.python.org/3/library/time.html#time.perf_counter>
2. Python Software Foundation — Tài liệu chuẩn thư viện `timeit` (`timeit.repeat` và lưu ý về `min()`): <https://docs.python.org/3/library/timeit.html#timeit.repeat>
3. Hỗ trợ tổng hợp câu hỏi định hướng phần Nghiên cứu mở rộng (mức AI-1): sử dụng trợ lý AI để hệ thống hóa các nguyên nhân gây nhiễu khi benchmark trên Windows/CPython, đã tự viết mã `nghien_cuu.py`, chạy thực nghiệm và đối chiếu lại với tài liệu chính thức của Python ở mục 1 và 2.
