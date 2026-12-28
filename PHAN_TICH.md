# Phân tích và thiết kế: hàng chờ giao theo giờ hẹn

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `queue: list[tuple[str, str]]`, `time: str`, `code: str` | `int`: chỉ số vị trí đã chèn `(time, code)` vào `queue` | Cùng giờ: xếp theo `code` tăng dần; trùng đúng `(time, code)`: trả `"Đơn đã có trong hàng chờ: <code>"`, không sửa `queue` |
| `cancel` | `queue: list[tuple[str, str]]`, `time: str`, `code: str` | `True` nếu đã xóa đúng `(time, code)` khỏi `queue` | Hủy lần 2, hủy trên `[]`, hoặc hủy cùng mã nhưng sai giờ: trả `False`, không xóa nhầm đơn khác |
| `pop_due` | `queue: list[tuple[str, str]]`, `now: str` | `list[str]`: danh sách mã đơn có giờ hẹn `< now` theo thứ tự, đồng thời xóa chúng khỏi `queue` | `now` sớm hơn mọi đơn: trả `[]`, giữ nguyên `queue`; `now` muộn hơn mọi đơn: lấy hết, `queue` thành `[]`; đơn đúng giờ `now` ở lại |

## 2. Vị trí chèn và vị trí tìm thấy trong cancel

- `bisect_left(queue, item)` luôn trả về **vị trí chèn** thích hợp để giữ thứ tự tăng dần của `queue`, **không** kiểm tra xem `item` có thực sự nằm trong `queue` hay không.
- Nếu không kiểm tra `pos < len(queue) and queue[pos] == (time, code)`:
  - Khi `item` lớn hơn mọi phần tử trong `queue`, `pos == len(queue)` $\to$ truy cập `queue[pos]` hoặc `del queue[pos]` sẽ gây `IndexError`.
  - Khi `item` không có nhưng nhỏ hơn phần tử tại `pos`, `del queue[pos]` sẽ **xóa nhầm** đơn đứng ngay sau nó (ví dụ đơn cùng mã nhưng khác giờ, hoặc đơn của khách khác).

### Chạy tay `cancel(queue, "10:00", "GH209")`
Hàng chờ kịch bản:
`queue = [('08:30', 'GH201'), ('09:00', 'GH203'), ('09:00', 'GH205'), ('10:15', 'GH209')]` (n = 4).
1. `item = ("10:00", "GH209")`.
2. `bisect_left(queue, ("10:00", "GH209"))`:
   - So sánh với `('09:00', 'GH205')` (chỉ số 2): `"10:00" > "09:00"` $\to$ tìm bên phải `[3..3]`.
   - So sánh với `('10:15', 'GH209')` (chỉ số 3): `"10:00" < "10:15"` $\to$ vị trí chèn là `pos = 3`.
3. Kiểm tra `pos < 4` (đúng) và `queue[3] == ("10:00", "GH209")`: `('10:15', 'GH209') != ('10:00', 'GH209')` $\to$ **Sai**.
4. Trả về `False`, giữ nguyên `('10:15', 'GH209')` trong `queue`.

## 3. Mẹo (now,)

- Trong Python, khi so sánh hai tuple khác độ dài mà tiền tố bằng nhau: `("09:00",)` (1 phần tử) luôn **nhỏ hơn** `("09:00", code)` (2 phần tử) với mọi chuỗi `code` (kể cả `code = ""`!).
- Trên hàng chờ kịch bản `queue = [('08:30', 'GH201'), ('09:00', 'GH203'), ('09:00', 'GH205'), ('10:15', 'GH209')]`:
  - `bisect_left(queue, ("09:00",))`:
    - `('08:30', 'GH201') < ('09:00',)` (vì `"08:30" < "09:00"`).
    - `('09:00', 'GH203') > ('09:00',)` (cùng `"09:00"`, tuple 2 phần tử lớn hơn tuple 1 phần tử).
    - Kết quả: **`1`** (đúng số đơn có giờ hẹn `< "09:00"` là 1 đơn `GH201`).
  - `bisect_left(queue, ("09:00", ""))`:
    - Cũng trả về **`1`** với mọi chuỗi `code` thông thường (`"" <= "GH203"`), nhưng nếu có đơn nào có `code == ""` thì `("09:00", "") == ("09:00", "")` vẫn đứng tại vị trí 1 (không nhỏ hơn hẳn), còn `("09:00",)` luôn nhỏ hơn tuyệt đối mọi `(time, code)` 2 phần tử nên tổng quát và an toàn hơn.

## 4. Thiết kế từng hàm và lưu đồ add

### Thiết kế từng hàm
- **`add(queue, time, code)`**:
  - **B1**: Tạo `item = (time, code)` và tìm `pos = bisect_left(queue, item)`.
  - **B2**: Nếu `pos < len(queue)` và `queue[pos] == item`, trả về `f"Đơn đã có trong hàng chờ: {code}"`.
  - **B3**: Gọi `queue.insert(pos, item)` và trả về `pos`.
- **`cancel(queue, time, code)`**:
  - **B1**: Tạo `item = (time, code)` và tìm `pos = bisect_left(queue, item)`.
  - **B2**: Nếu `pos < len(queue)` và `queue[pos] == item`, xóa `del queue[pos]` và trả về `True`.
  - **B3**: Trả về `False`.
- **`pop_due(queue, now)`**:
  - **B1**: Tìm `end_idx = bisect_left(queue, (now,))`.
  - **B2**: Trích `due_codes = [order[1] for order in queue[:end_idx]]`.
  - **B3**: Xóa `del queue[:end_idx]` và trả về `due_codes`.

### Lưu đồ hàm `add(queue, time, code)`
```text
[Bắt đầu: queue, time, code]
           |
           v
[item = (time, code); pos = bisect_left(queue, item)]
           |
           v
< pos < len(queue) và queue[pos] == item ? >
   |--(Đúng)--> [Trả về "Đơn đã có trong hàng chờ: " + code]
   |--(Sai)---> [queue.insert(pos, item)] --> [Trả về pos]
```

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `add` 3 đơn cùng `09:00`: `GH9`, `GH1`, `GH5` (Bẫy 1) | Hàng chờ: `['GH1', 'GH5', 'GH9']` | `['GH1', 'GH5', 'GH9']` |
| `add(q, "09:00", "GH203")` khi đã có (Bẫy 2) | `"Đơn đã có trong hàng chờ: GH203"`, `q` không đổi | `"Đơn đã có trong hàng chờ: GH203"` |
| `cancel(q, "09:00", "GH205")` lần 1 rồi lần 2 (Bẫy 3) | Lần 1 `True`, lần 2 `False` | `True`, `False` |
| `cancel(q, "10:00", "GH209")` và `cancel([], "08:00", "A")` (Bẫy 3) | `False`, `False`, `('10:15', 'GH209')` vẫn còn | `False`, `False` |
| `pop_due([("08:00", "A"), ("09:00", "B")], "09:00")` và `"07:00"`, `"23:59"` (Bẫy 4) | `"07:00" -> []`, `"09:00" -> ["A"]`, `"23:59" -> ["A", "B"]` | Đúng như mong đợi |
| 50.000 thao tác thêm/hủy ngẫu nhiên (Bẫy 5) | Xong `< 2 giây`, khớp `sorted(model)` | `5 passed in 0.30s` |

## 6. Độ phức tạp

- **Tìm vị trí (`bisect_left`)**: **$O(\log n)$** phép so sánh cho cả `add`, `cancel`, `pop_due`.
- **Chèn (`queue.insert(pos, item)`)**: **$O(n)$** trong trường hợp trung bình/xấu nhất vì Python `list` phải dời các phần tử từ `pos` về cuối sang phải 1 ô (tốt nhất $O(1)$ khi chèn cuối).
- **Xóa (`del queue[pos]` / `del queue[:end_idx]`)**: **$O(n)$** vì phải dời các phần tử phía sau về trái.
- **So với cách cũ (`append` + `sort()`)**:
  - Cách cũ tốn $O(n \log n)$ cho **mỗi lần** thêm (nếu danh sách chưa biết đã sắp) hoặc ít nhất $O(n)$ của Timsort; hủy phải duyệt $O(n)$ tìm phần tử.
  - Dùng `bisect_left` chỉ tốn $O(\log n)$ để tìm vị trí (nhanh hơn rất nhiều khi so sánh tuple) và thao tác dời vùng nhớ liên tiếp trên C-array của Python `list` rất nhanh nên 50.000 thao tác chỉ mất ~0.3 giây.
