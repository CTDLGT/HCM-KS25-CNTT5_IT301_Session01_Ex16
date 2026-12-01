# Phân tích và thiết kế đối soát đơn hàng

> Tài liệu tham khảo do Codex tạo. Đề quy định AI-0 cho bài này, nên bản tham khảo không đáp ứng điều kiện tự làm để nộp.

## 1. Input và Output

Hai đầu vào là `ours` và `carrier`, đều là danh sách mã đơn dạng chuỗi. Chuẩn hóa nghĩa là bỏ khoảng trắng ở hai đầu và đổi sang chữ hoa. Các hàm giữ nguyên dữ liệu đầu vào.

| Tình huống | `same_orders_v1` và `same_orders_v2` | `reconcile_message` |
|---|---|---|
| Cùng mã, cùng số lần, khác thứ tự hoặc cách viết | `True` | `Khớp 5 đơn.` nếu mỗi bên có 5 đơn |
| Cùng tập mã nhưng khác số lần xuất hiện | `False` | `Lệch: có mã đơn không khớp.` |
| Khác số đơn | `False` ngay | `Lệch: số đơn khác nhau (5 và 4).` nếu hai bên có 5 và 4 đơn |
| Hai danh sách rỗng | `True` | `Chưa có đơn để đối soát.` |
| Hai danh sách có 50.000 đơn và khớp nhau | `True` | `Khớp 50000 đơn.` trong giới hạn 3 giây |

## 2. Giải pháp 1 — Ghép và xóa một lần

Tạo bản sao đã chuẩn hóa của danh sách vận chuyển. Với mỗi mã bên mình, tìm rồi xóa đúng một lần xuất hiện trong bản sao. Nếu một mã hết lượt ghép, hai danh sách lệch.

Trong ví dụ ngày 11/11, sau chuẩn hóa, bản sao ban đầu là `[DH9003, DH9001, DH9005, DH9002, DH9004]`. Xóa lần lượt `DH9001` đến `DH9005` thì bản sao rỗng và kết quả là `True`.

```text
Nếu hai danh sách khác độ dài, trả về False
còn_lại ← bản sao đã chuẩn hóa của carrier
Với mỗi mã trong ours
    Chuẩn hóa mã
    Nếu còn_lại không có mã đó, trả về False
    Xóa đúng một lần xuất hiện của mã đó
Trả về True
```

## 3. Giải pháp 2 — Sắp xếp bản sao

Chuẩn hóa và sắp xếp hai bản sao rồi so sánh trực tiếp. Sau khi sắp xếp, các lần xuất hiện của một mã nằm liền nhau. Hai bản sao bằng nhau khi từng mã có cùng số lần xuất hiện.

Trong ví dụ ngày 11/11, cả hai bản sao sau khi sắp xếp đều là `[DH9001, DH9002, DH9003, DH9004, DH9005]`, nên kết quả là `True`.

```text
Nếu hai danh sách khác độ dài, trả về False
A ← bản sao của ours đã chuẩn hóa và sắp xếp
B ← bản sao của carrier đã chuẩn hóa và sắp xếp
Trả về A bằng B
```

## 4. Đo thời gian bằng timeit

Đo trên Python 3.12.9, Windows 11, bộ xử lý Intel64 Family 6 Model 186 Stepping 3. Tạo các mã khác nhau, trộn bản thứ nhất bằng `Random(16)`, rồi đảo ngược để tạo bản thứ hai. Như vậy mỗi lần ghép của v1 phải tìm đến cuối phần còn lại. Số ghi dưới đây là thời gian nhanh nhất trong 5 đợt, quy về một lượt gọi. Mỗi đợt gọi v1 một lần và v2 30 lần.

| Số đơn mỗi bên | Giải pháp 1 (giây) | Giải pháp 2 (giây) |
|---:|---:|---:|
| 1.000 | 0,003397 | 0,000340 |
| 2.000 | 0,015400 | 0,000770 |
| 4.000 | 0,054463 | 0,001670 |

```python
from random import Random
from timeit import repeat
from doi_soat import same_orders_v1, same_orders_v2

for n in (1000, 2000, 4000):
    ours = [f"DH{i:06d}" for i in range(n)]
    Random(16).shuffle(ours)
    carrier = ours[::-1]
    for solve, runs in ((same_orders_v1, 1), (same_orders_v2, 30)):
        elapsed = min(repeat(lambda: solve(ours, carrier), repeat=5, number=runs))
        print(n, solve.__name__, elapsed / runs)
```

## 5. So sánh

Gọi `n` là số mã mỗi bên và xem độ dài mã là hữu hạn cố định.

| Tiêu chí | Ghép và xóa một lần | Sắp xếp bản sao |
|---|---|---|
| Thời gian xấu nhất | O(n²) vì các lần tìm và xóa trên list | O(n log n) do hai lần sắp xếp |
| Bộ nhớ phụ | O(n), một bản sao | O(n), hai bản sao và bộ nhớ sắp xếp |
| Kết quả đo ở 4.000 đơn | 0,054463 giây | 0,001670 giây |
| Dễ đọc và bảo trì | Ý tưởng ghép trực quan, cần xử lý trường hợp không tìm được mã | Ba thao tác rõ ràng gồm chuẩn hóa, sắp xếp và so sánh |
| Phù hợp với bối cảnh | Phù hợp để minh họa trên dữ liệu nhỏ | Phù hợp hơn với 50.000 đơn mỗi bên |

`reconcile_message` dùng v2 vì tăng chậm hơn khi số đơn tăng và bộ kiểm tra xác nhận dữ liệu 50.000 đơn xử lý trong 3 giây. Hàm kiểm tra độ dài và trường hợp rỗng trước khi sắp xếp.

## 6. Chạy tay với số lần xuất hiện khác nhau

Đầu vào là `[DH9001, DH9001, DH9002]` và `[DH9001, DH9002, DH9002]`.

| Bước | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| 1 | Hai bên đều có 3 đơn. Sao chép bên vận chuyển. | Hai bên đều có 3 đơn. Chuẩn hóa và sắp xếp hai bên. |
| 2 | Xóa `DH9001` đầu tiên. Bản sao còn `[DH9002, DH9002]`. | Vị trí 1 đều là `DH9001`. |
| 3 | Lần gặp `DH9001` thứ hai không còn mã để ghép. Trả về `False`. | Vị trí 2 là `DH9001` và `DH9002`. Trả về `False`. |
