# Phân tích và thiết kế: tối ưu báo cáo phương án trả góp

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `count_plans` | `amount`: số nguyên, số triệu cần trả | Số dãy các kỳ 1, 2 hoặc 3 triệu trả hết `amount` | `amount < 0` trả `0` |
| `count_plans_limited` | `amount`, `max_terms`: hai số nguyên | Số dãy dùng không quá `max_terms` kỳ để trả hết `amount` | `amount < 0` hoặc `max_terms < 0` trả `0`; `amount == 0` và `max_terms == 0` trả `1` |
| `plan_report` | `amounts`: danh sách số nguyên; `max_terms`: số nguyên | Danh sách một dòng mô tả cho mỗi khoản | Khoản âm hoặc bằng 0 ghi "số tiền không hợp lệ"; `max_terms <= 0` ghi "số kỳ tối đa không hợp lệ" |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `count_plans_slow` | Nếu `amount < 0` thì 0; nếu `amount == 0` thì 1 | Cộng số cách của ba phần còn lại | Giảm `amount` đi 1, 2 hoặc 3 | Khoản 22 cần call stack tối đa khoảng 23 lớp; khoản rất lớn có thể tràn đệ quy |
| `count_plans` | Mảng bắt đầu `plans[0] = 1` | Cộng ba kết quả trước đó | Duyệt tăng từ 1 đến `amount` | Không đệ quy; độ sâu call stack 1 |
| `count_plans_limited` | Trạng thái 0 kỳ: còn đúng `0` triệu thì có 1 cách | Sau mỗi kỳ, chuyển từ ba số tiền trước sang số tiền hiện tại | Duyệt tăng số kỳ và số tiền | Không đệ quy; độ sâu call stack 1 |

`count_plans` và `count_plans_limited` dùng vòng lặp vì bài toán chỉ cần các trạng thái theo số tiền hoặc số kỳ, có thể tính tuần tự. Vòng lặp tránh tràn call stack ở khoản 3000 và tránh tính lại các bài toán con.

## 3. Cây lời gọi count_plans_slow(5); các bài toán con bị tính lặp lại

Tổng số lời gọi hàm của `count_plans_slow(5)` là 46.

```text
slow(5)
├── slow(4)
│   ├── slow(3)
│   │   ├── slow(2)      <- tính lại ở nhiều nhánh
│   │   │   ├── slow(1)
│   │   │   ├── slow(0)
│   │   │   └── slow(-1)
│   │   ├── slow(1)
│   │   └── slow(0)
│   ├── slow(2)          <- tính lại từ nhánh slow(4)
│   └── slow(1)
├── slow(3)              <- tính lại từ nhánh slow(5)
│   ├── slow(2)
│   ├── slow(1)
│   └── slow(0)
└── slow(2)              <- tính lại từ nhánh slow(5)
    ├── slow(1)
    └── slow(0)
```

Bài toán con bị lặp gồm `slow(4)`, `slow(3)`, `slow(2)`, `slow(1)`, `slow(0)`, `slow(-1)` và `slow(-2)`. Các giá trị nhỏ như `slow(2)` và `slow(1)` xuất hiện lặp lại nhiều lần, là lý do bản cũ tăng trưởng rất nhanh.

## 4. Bài toán con của count_plans_limited; số lượng; độ sâu call stack

Để đếm với giới hạn kỳ, cần nhớ số dãy trả đúng `k` kỳ còn lại `i` triệu. Hai tham số của bài toán con là `(i, k)`, với `0 <= i <= amount` và `0 <= k <= max_terms`.

Với khoản 200 triệu và tối đa 120 kỳ, lưới tối đa có `(200 + 1) * (120 + 1) = 24321` bài toán con. Cài đặt cuộn mảng chỉ cần lưu trạng thái của một số kỳ, do đó bộ nhớ bằng O(amount). Độ sâu call stack là 1 vì không dùng đệ quy.

## 5. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ (kể cả call stack) |
|---|---|---|
| `count_plans_slow` | O(3^n) | O(n) cho call stack |
| `count_plans` | O(n) | O(n) |
| `count_plans_limited` | O(n*t) | O(n) |

## Nghiên cứu mở rộng

cProfile, pstats và cache_info:

| Số đo | Giá trị |
|---|---|
| Số lần gọi `count_plans_slow(22)` | `1468189` lời gọi đệ quy trong số `1468190` lượt hàm của profile |
| `hits / misses / currsize` với 22 | `hits=42`, `misses=25`, `currsize=25` |

`cProfile` là công cụ chuẩn của Python để đo thời gian và số lần gọi từng hàm. `pstats.Stats` dùng để thống kê và sắp xếp kết quả. Với hàm được trang trí `lru_cache`, `cache_info()` trả `hits` (số truy cập đã có trong cache), `misses` (số lần tham số được tính lần đầu), `currsize` (số tham số đang lưu trong cache), và các chỉ số khác.

Vì sao `misses` bằng số bài toán con khác nhau: mỗi tham số xuất hiện lần đầu tạo một cache miss; mọi lần gọi sau với tham số đó tạo hit. Vì vậy số miss chính là số giá trị đầu vào khác nhau từng được đệ quy tính trong lần gọi đầu tiên.

Lập luận gửi bộ phận rủi ro: bản cũ lặp lại tính toán các bài toán con, trong khi bản tối ưu tính từng số tiền một lần hoặc cuộn theo số kỳ. Các số đo cProfile và cache_info cho thấy bản mới loại bỏ phần tính lặp và chạy dưới ngân sách 2 giây cho khoản 3000 triệu.

Nguồn đã đọc:

1. Python Docs, "The Python Profilers": https://docs.python.org/3/library/profile.html
2. Python Docs, "functools.lru_cache": https://docs.python.org/3/library/functools.html#functools.lru_cache
