"""Hàng chờ giao theo giờ hẹn của tài xế GHN: list (giờ, mã đơn) luôn xếp tăng dần, thao tác bằng bisect."""
from bisect import bisect_left, insort


def add(queue, time, code):
    """Thêm (time, code) đúng vị trí; trả vị trí đã chèn, hoặc thông báo nếu đơn đã có cùng giờ hẹn."""
    item = (time, code)
    pos = bisect_left(queue, item)
    # Kiểm tra queue[pos] == item vì bisect_left chỉ trả về vị trí chèn, không đảm bảo phần tử đã tồn tại
    if pos < len(queue) and queue[pos] == item:
        return f"Đơn đã có trong hàng chờ: {code}"
    queue.insert(pos, item)
    return pos


def cancel(queue, time, code):
    """Xóa (time, code) khỏi hàng chờ; trả True nếu đã xóa, False nếu không có."""
    item = (time, code)
    pos = bisect_left(queue, item)
    # Phải kiểm tra pos < len(queue) và queue[pos] == item để tránh xóa nhầm đơn khác giờ hoặc vượt biên
    if pos < len(queue) and queue[pos] == item:
        del queue[pos]
        return True
    return False


def pop_due(queue, now):
    """Lấy ra (khỏi hàng chờ) mọi đơn có giờ hẹn trước now, theo thứ tự; trả list mã đơn."""
    # Tuple 1 phần tử (now,) nhỏ hơn mọi (now, code), nên bisect_left tìm đúng biên trước giờ now
    end_idx = bisect_left(queue, (now,))
    due_codes = [order[1] for order in queue[:end_idx]]
    del queue[:end_idx]
    return due_codes


if __name__ == "__main__":
    queue = []
    for time, code in [("09:00", "GH205"), ("08:30", "GH201"), ("09:00", "GH203"), ("10:15", "GH209"), ("09:00", "GH203")]:
        print("Thêm", code, time, "->", add(queue, time, code))
    print("Hàng chờ:", queue)
    print("Hủy GH205 09:00:", cancel(queue, "09:00", "GH205"))
    print("Hủy GH205 09:00:", cancel(queue, "09:00", "GH205"))
    print("Hủy GH209 10:00:", cancel(queue, "10:00", "GH209"))
    print("Đến 09:00, giao:", pop_due(queue, "09:00"))
    print("Đến 09:01, giao:", pop_due(queue, "09:01"))
    print("Còn lại:", queue)
