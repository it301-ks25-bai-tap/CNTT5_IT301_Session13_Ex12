# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code(code, max_uses)` | `code: str`, `max_uses: int` | `"Đã thêm mã <CODE> (<max_uses> lượt)"` | Trùng mã (kể cả khác hoa/thường, khoảng trắng): `"Mã đã tồn tại: <CODE>"`; `max_uses < 1` hoặc không phải `int`: `"Số lượt không hợp lệ: <max_uses>"` |
| `use(customer, code)` | `customer: str`, `code: str` | `"Áp dụng <CODE> cho <CUST> (còn <n> lượt)"` | Mã chưa có: `"Mã không tồn tại: <CODE>"`; khách đã dùng: `"<CUST> đã dùng mã <CODE>"`; hết lượt: `"Mã <CODE> đã hết lượt"` |
| `remaining(code)` | `code: str` | `int >= 0` (số lượt còn lại) | Mã không tồn tại: `-1` |

## 2. Chạy tay `use` của kịch bản

Ban đầu: `XANH50` có `2` lượt, `_used = set()`.

| Lệnh | Lượt còn lại `XANH50` | Các cặp `(khách, mã)` đã dùng | Thông báo |
|---|---:|---|---|
| `use("KH001", "XANH50")` | `1` | `{("KH001", "XANH50")}` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| `use("kh001", " xanh50")` | `1` | `{("KH001", "XANH50")}` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` | `0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |
| `use("KH003", "XANH50")` | `0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Mã XANH50 đã hết lượt` |
| `use("KH003", "TET2026")` | `0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Mã không tồn tại: TET2026` |

*(Sau đó `remaining("XANH50") -> 0`, `remaining("TET2026") -> -1`.)*

## 3. Thiết kế dữ liệu, khóa tuple

- Để trả lời cả **"mã còn mấy lượt"** và **"khách đã dùng mã này chưa"** trong **$O(1)$ trung bình**, ta dùng 2 cấu trúc bảng băm chuẩn của Python:
  1. `self._remaining` (`dict`): ánh xạ `code_norm -> số_lượt_còn_lại`.
  2. `self._used` (`set`): lưu các cặp `(cust_norm, code_norm)` đã áp dụng thành công.
- **Vì sao `(khách, mã)` là `tuple`:** `tuple` chứa các chuỗi là đối tượng **bất biến (immutable)** và **băm được (hashable)**, nên dùng làm phần tử trong `set` được; nếu dùng `list` sẽ bị `TypeError: unhashable type: 'list'`.

## 4. Thứ tự kiểm tra

- Thứ tự trong `use`: `(1) mã tồn tại -> (2) khách đã dùng mã -> (3) mã còn lượt`.
- Nếu đổi thứ tự (2) và (3): ví dụ `add_code("A", 1)`, `KH1` dùng `"A"` lần 1 (còn `0` lượt), rồi `KH1` gọi lại `use("KH1", "A")`:
  - Theo đúng đặc tả `(2) -> (3)`: báo `"KH1 đã dùng mã A"`.
  - Nếu kiểm tra `(3)` trước `(2)`: báo `"Mã A đã hết lượt"`, che mất lý do thực sự là khách này đã dùng mã rồi.

## 5. Chi phí nếu dùng `list`

- Nếu lưu danh sách khách đã dùng mã bằng `list` thay cho `set`, ở kịch bản 100.000 yêu cầu của 80.000 khách cho mã 60.000 lượt:
  - 60.000 lượt đầu mỗi lần kiểm tra `cust not in list` phải duyệt tối đa độ dài hiện tại của `list` $\Rightarrow \frac{60.000 \times 59.999}{2} \approx 1,8 \times 10^9$ phép so sánh.
  - 40.000 lượt sau (từ lượt 60.001 đến 100.000) mỗi lần tìm kiếm trong `list` 60.000 phần tử tốn trung bình `30.000–60.000` phép so sánh $\Rightarrow$ thêm khoảng $1,2 \times 10^9$ đến $2,4 \times 10^9$ phép so sánh.
  - Tổng lên tới **hàng tỷ ($> 3 \times 10^9$) phép so sánh** ($O(n^2)$), vượt xa giới hạn 2 giây.

## 6. Kịch bản riêng (dự đoán và chạy thật)

Kịch bản: `add_code("TET20", 2)`, sau đó gọi lần lượt:
1. `use("KH1", "TET20")` -> dự đoán: `"Áp dụng TET20 cho KH1 (còn 1 lượt)"`
2. `use("kh1 ", "tet20")` -> dự đoán: `"KH1 đã dùng mã TET20"`
3. `use("KH2", "TET20")` -> dự đoán: `"Áp dụng TET20 cho KH2 (còn 0 lượt)"`
4. `use("KH3", "TET20")` -> dự đoán: `"Mã TET20 đã hết lượt"`

*(Kết quả chạy thật khớp 100% với dự đoán.)*

## 7. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bẫy 1: `use("KH001", "XANH50")` rồi `use("KH001", "XANH50")`, sau đó `use("KH001", "TET10")` | Lần 2: `"KH001 đã dùng mã XANH50"`; mã khác vẫn `"Áp dụng TET10..."` | Đạt (`test_moi_khach_mot_lan`, `test_ma_khong_ton_tai_va_khach_dung_nhieu_ma`) |
| Bẫy 2: `add_code("XANH50", 1)`, `use("KH001", "XANH50")`, `use("KH002", "XANH50")` | Lần 2: `"Mã XANH50 đã hết lượt"`, `remaining("XANH50") == 0` | Đạt (`test_het_luot`) |
| Bẫy 3: `add_code("XANH50", 5)`, `use("KH001", "XANH50")`, `use("kh001 ", " xanh50")` | `"KH001 đã dùng mã XANH50"`, `remaining("XANH50") == 4` | Đạt (`test_moi_khach_mot_lan`) |
| Bẫy 4a: `add_code("XANH50", 2)`, `add_code(" xanh50", 9)` | `"Mã đã tồn tại: XANH50"`, lượt vẫn giữ `2` | Đạt (`test_them_ma`) |
| Bẫy 4b: `add_code("SANBAY", 0)` | `"Số lượt không hợp lệ: 0"`, `remaining("SANBAY") == -1` | Đạt (`test_them_ma`) |
| Bẫy 5: `100.000` lượt của `80.000` khách cho mã `60.000` lượt | Xong trong `2` giây, đúng `60.000` lần `"Áp dụng"`, `remaining == 0` | Đạt (`test_100000_luot`, pass trong `~0.15s`) |

## 8. Độ phức tạp

Gọi $M$ là số mã khuyến mãi đã thêm, $U$ là số lượt áp dụng thành công đã lưu trong `_used`, $L$ là độ dài chuỗi đầu vào (hằng số nhỏ).

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize(text)` | $O(L)$ | $O(L)$ |
| `add_code(code, max_uses)` | $O(1)$ trung bình (không tính $O(L)$ chuẩn hóa) | $O(1)$ cho mỗi mã mới (tổng $O(M)$) |
| `use(customer, code)` | $O(1)$ trung bình (tra `dict` + `set`, cập nhật `set`) | $O(1)$ cho mỗi lần áp dụng thành công (tổng $O(U)$) |
| `remaining(code)` | $O(1)$ trung bình | $O(1)$ |
