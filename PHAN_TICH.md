# Phân tích và thiết kế: báo cáo cuối ca The Coffee House

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Ghi đơn mới | Số thứ tự món (`str`), số ly (`str`) | `Đã ghi <MÃ>: <số ly> ly <tên món>.` | Món ngoài `1-5` / số ly ngoài `1-20` (Bẫy 5): `Lỗi: <thông báo tương ứng>` |
| 2. Báo cáo cuối ca | Không có | `Tổng: <a> ly, <b> món.`, `Bán chạy nhất: <món> (<k> ly).`, `3 đơn gần nhất: <mã>, ...` | Sổ rỗng (Bẫy 2): `Ca này chưa có đơn nào.`; bằng số ly lấy món trước (Bẫy 1) |
| 3. Tra cứu đơn | Mã đơn (`str`, không phân biệt hoa thường) | `<MÃ>: <số ly> ly <tên món>.` | Không tìm thấy: `Không tìm thấy đơn.` |
| 4. Đo so sánh | Không có | Bảng `n \| bản cũ (ms) \| bản mới (ms)` với `5000, 10000, 20000` | Không có |
| 5. Thoát | Chọn `5` (hoặc số khác `1-5`) | `Đã chốt ca. Hẹn gặp lại!` và dừng | Menu chính sai (Bẫy 5): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

- **Luồng chương trình:** Khởi tạo `orders = make_orders()` -> lặp `while True` in menu, đọc lựa chọn `1-5` -> gọi chức năng tương ứng (`add_menu`, `report_menu`, tra cứu, `benchmark_menu`, hoặc thoát).

## 2. Các đoạn của report_slow

| Đoạn | Việc làm | Thao tác list | Số bước theo n, d | Big-O |
|---|---|---|---|---|
| 1 (`drinks = drinks + [order[1]]`) | Lọc danh sách `d` món khác nhau | `not in`, nối list `+` tạo mảng mới mỗi lần thêm món | `~ n × d + d²/2` | `O(n·d + d²)` |
| 2 (vòng `for drink` lồng `for order`) | Đếm tổng ly cho từng món và tìm max | Duyệt `orders` lặp lại `d` lần | `d × n` | `O(n·d)` |
| 3 (`total += order[2]`) | Tính tổng số ly | Duyệt tuần tự `orders` | `n` | `O(n)` |
| 4 (`recent.insert(0, order[0])`) | Đưa đơn vào đầu list `recent`, rồi `pop()` về `top` | `insert(0, ...)` dời toàn bộ phần tử sau mỗi đơn | `n(n - 1)/2 + (n - top)` | `O(n²)` |

- **Đoạn chậm nhất khi `n` lớn:** Đoạn 4 (`recent.insert(0, order[0])`) vì mỗi lần chèn vào đầu list phải dịch chuyển toàn bộ phần tử đang có, tổng độ phức tạp là `O(n²)` (kể cả khi `d` nhỏ).

## 3. Thiết kế report_fast
- **Thay thế từng đoạn:**
  - Đoạn 1 + 2 + 3: Chỉ duyệt `orders` 1 lượt để vừa cộng `total`, vừa gom bộ `(tên món, vị trí đầu tiên, số ly)` vào list `items` (`O(n)`). Sau đó `items.sort()` (`O(n log n)`) để gom các đơn cùng món cạnh nhau và duyệt 1 lượt nữa tính tổng ly từng món, chọn món nhiều ly nhất (nếu bằng nhau chọn món có vị trí đầu tiên nhỏ hơn).
  - Đoạn 4: Không dùng `insert(0, ...)` hay `pop(0)`; chỉ duyệt ngược `min(top, len(orders))` phần tử cuối sổ và `append` vào `recent` (`O(top)`).
- **Không dùng:** `dict`, `set`, `insert(0)`, `pop(0)`, `+` trong vòng lặp, hay gọi `report_slow`; giữ nguyên `orders`.

## 4. Big-O và số đo

| Bản | Big-O thời gian | Bộ nhớ phụ |
|---|---|---|
| report_slow | `O(n² + n·d)` | `O(n + d)` |
| report_fast | `O(n log n)` | `O(n)` |

Phiên bản Python, máy đo: Python 3.14.5, Windows

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 5.000 | 6.8 | 1.6 |
| 10.000 | 18.2 | 3.1 |
| 20.000 | 58.0 | 8.5 |

## Nghiên cứu mở rộng

Cách đo thời gian đáng tin: Dùng `time.perf_counter()` (đồng hồ phân giải cao, không bị đổi giờ hệ thống) hoặc `timeit.repeat()` (tự tắt bộ thu gom rác `gc` khi đo và chạy lặp nhiều lần). Nên lấy **nhỏ nhất (min)** hoặc **trung vị (median)** thay vì đo một lần để loại nhiễu do hệ điều hành chuyển ngữ cảnh hoặc tiến trình nền chen vào.

| Cách đo | Nhỏ nhất | Lớn nhất | Trung vị |
|---|---|---|---|
| 20 lần perf_counter | 22.65 ms | 46.65 ms | 33.81 ms |
| timeit.repeat | 31.71 ms | 36.49 ms | 33.51 ms |

Giải thích: Các lần đo chênh nhau (nhất là `perf_counter` dao động từ `22.65 ms` đến `46.65 ms`) vì CPU chia sẻ thời gian cho nhiều tiến trình nền của hệ điều hành, dọn bộ nhớ (GC) của Python và trạng thái cache CPU; `timeit.repeat` chạy trung bình 10 lần/nhóm nên kết quả ổn định hơn.

Nguồn đã đọc:

1. Python Software Foundation — `time.perf_counter`: https://docs.python.org/3/library/time.html#time.perf_counter
2. Python Software Foundation — `timeit` module (`timeit.repeat`): https://docs.python.org/3/library/timeit.html#timeit.repeat
