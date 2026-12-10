# Phân tích và thiết kế — Agribank Pending Transfers CLI

## 1. Cấu trúc và luồng chương trình

`TransferLine` là hàng đợi liên kết đơn giữ `head`, `tail`, `size`. Mỗi `Node` có mã lệnh, tài khoản nhận, số tiền và `next`. `add_last` và `remove_first` chỉ đổi con trỏ đầu/cuối và size, không duyệt node, không lưu queue bằng list. CLI theo dõi các mã đã cấp để không tái sử dụng mã sau khi xử lý.

```text
Khởi tạo make_line() với LC0001..LC0004
Lặp menu:
  1: duyệt hàng đợi để in từng lệnh, tổng số lượng và tổng tiền
  2: nhập tài khoản; xác thực 13 chữ số; nhập tiền nguyên trong khoảng;
     cấp mã tiếp theo, thêm cuối và báo số lệnh còn chờ
  3: nếu rỗng thì báo; nếu không, nhận k nguyên dương và lấy đầu tối đa k lần
  4: tạo riêng dữ liệu benchmark; đo riêng pop(0)/remove_first;
     in số đo từng n và sys.getsizeof theo công thức của máy hiện tại
  5: thoát
  lựa chọn khác: báo không hợp lệ và lặp lại menu
```

## 2. Input/Output và trường hợp biên

| Chức năng | Input và output |
|---|---|
| Xem lệnh chờ | Không có thêm input. In từng `mã | tài khoản | số tiền`, sau đó `Tổng: <n> lệnh, <tổng tiền>`. Khi rỗng vẫn in tổng 0. |
| Nhập lệnh | Nhận tài khoản 13 chữ số rồi tiền nguyên từ 10.000 đến 500.000.000; thành công in mã tăng dần, tiền và số lệnh chờ. Sai độ dài/tài khoản không phải chữ số in `Lỗi: Số tài khoản phải gồm 13 chữ số`. |
| Sai số tiền | Tiền thập phân, âm, dưới/trên giới hạn hoặc không chuyển được sang số nguyên in `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000`. |
| Xử lý lệnh | Nhận k nguyên dương; lấy đầu FIFO tối đa k lần, in từng mã và số đã xử lý/còn lại. k lớn hơn queue thì xử lý hết. Nhập sai in `Lỗi: Số lượng phải là số nguyên dương`; queue rỗng báo `Không còn lệnh chờ xử lý.`. |
| Đo | Không cần input; in tiêu đề, kết quả n=10.000/20.000/40.000 và dung lượng list slot/node đo được trên runtime đang chạy. |
| Menu sai/thoát | Lựa chọn khác 1–5 in `Lựa chọn không hợp lệ.`. Chọn 5 in thông báo thoát. |

Sau khi lấy node cuối, `head = tail = None` và `size = 0`; enqueue tiếp theo đặt node mới vào cả `head` và `tail`, mã lệnh vẫn tăng nên không bị dùng lại.

## 3. Con trỏ enqueue/dequeue

### Thêm cuối

```text
Trước: head -> A -> ... -> tail -> None
Thao tác: tail.next = X; tail = X; size += 1
Sau:   head -> A -> ... -> tail_cũ -> X(tail) -> None
```

Nếu queue rỗng, `head = tail = X`.

### Lấy đầu

```text
Trước: head -> X -> B -> ... -> tail -> None
Thao tác: head = X.next; size -= 1; X.next = None
Sau:   head -> B -> ... -> tail -> None
```

Nếu X là node cuối, sau khi đổi `head` thành `None`, cũng đặt `tail = None`.

## 4. Độ phức tạp và benchmark

- Một lần `list.pop(0)` là O(n) vì phải dời các tham chiếu còn lại.
- Một lần `remove_first` là O(1).
- Lấy hết n phần tử bằng `pop(0)` là O(n²); bằng `remove_first` là O(n).
- Benchmark tạo list và node trước khi bắt đầu bộ đếm. Trong đoạn đo chỉ còn vòng lặp lấy phần tử đầu; thời gian thực tế phụ thuộc máy và runtime, nên các ô dưới cần được lấy từ lần chạy chức năng 4 chứ không cố định theo ví dụ đề.

| n | pop(0) (ms) | remove_first (ms) | Hệ số tăng so với n trước |
|---:|---:|---:|---|
| 10.000 | Chạy chức năng 4 | Chạy chức năng 4 | Mốc đầu |
| 20.000 | Chạy chức năng 4 | Chạy chức năng 4 | Inferred từ hai lần chạy; lý thuyết ~4x / ~2x |
| 40.000 | Chạy chức năng 4 | Chạy chức năng 4 | Inferred từ hai lần chạy; lý thuyết ~4x / ~2x |

Tỷ lệ thời gian đo có nhiễu hệ điều hành/runtime; kỳ vọng lý thuyết khi n gấp đôi là gần 4 lần với pop(0) và gần 2 lần với remove_first.

## 5. Bộ nhớ và kết luận

- Bộ nhớ một slot list là `sys.getsizeof([None]) - sys.getsizeof([])`.
- Bộ nhớ node dùng công thức `sys.getsizeof(node) + sys.getsizeof(node.__dict__)`, đo trực tiếp trên Python đang chạy; kết quả không cố định giữa các phiên bản và kiến trúc.
- Chênh lệch tại 40.000 phần tử là `(node_bytes - list_slot_bytes) * 40000 / 1024` KiB. Thay số đo runtime để báo con số thực tế; không nên đưa số cứng từ máy khác.
- Node tốn hơn một slot list vì ngoài tham chiếu dữ liệu còn có object header, dictionary thuộc tính và các trường tham chiếu; list chủ yếu lưu pointer liên tiếp.

Kết luận: queue liên kết phù hợp khi cần enqueue/dequeue FIFO ổn định O(1), đặc biệt khi xử lý đầu danh sách lớn. Đổi lại, node có overhead bộ nhớ đáng kể và cấp phát phân tán; nếu ưu tiên bộ nhớ/cache locality, nên so sánh thêm `collections.deque` trước khi chọn cấu trúc triển khai cho production.
