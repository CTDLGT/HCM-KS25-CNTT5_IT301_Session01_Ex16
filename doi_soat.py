"""Đối soát danh sách đơn giữa hệ thống Shopee và đơn vị vận chuyển."""


def normalize_code(code):
    """Có sẵn: chuẩn hóa mã đơn (bỏ khoảng trắng hai đầu, chữ hoa)."""
    return code.strip().upper()


def same_orders_v1(ours, carrier):
    """Giải pháp thứ nhất của bạn. Trả về True nếu hai list có cùng các mã đơn, mỗi mã cùng số lần, không kể thứ tự (xem đề, mục 2.1)."""
    # Chuẩn hóa rồi ghép từng đơn với một đơn chưa ghép. O(n²) thời gian, O(n) bộ nhớ.
    if len(ours) != len(carrier):
        return False

    remaining = [normalize_code(code) for code in carrier]
    for code in ours:
        normalized = normalize_code(code)
        try:
            remaining.remove(normalized)
        except ValueError:
            return False
    return True


def same_orders_v2(ours, carrier):
    """Giải pháp thứ hai của bạn, khác cách làm với giải pháp thứ nhất. Trả về như mục 2.1."""
    # So hai bản đã chuẩn hóa và sắp xếp. O(n log n) thời gian, O(n) bộ nhớ.
    if len(ours) != len(carrier):
        return False

    ours_sorted = sorted(normalize_code(code) for code in ours)
    carrier_sorted = sorted(normalize_code(code) for code in carrier)
    return ours_sorted == carrier_sorted


def reconcile_message(ours, carrier):
    """Trả về thông báo đối soát, dùng giải pháp bạn chọn (xem đề, mục 2.2)."""
    # Kiểm tra số lượng trước, sau đó dùng v2. Tối đa O(n log n) thời gian và O(n) bộ nhớ.
    if len(ours) != len(carrier):
        return f"Lệch: số đơn khác nhau ({len(ours)} và {len(carrier)})."
    if not ours:
        return "Chưa có đơn để đối soát."
    if same_orders_v2(ours, carrier):
        return f"Khớp {len(ours)} đơn."
    return "Lệch: có mã đơn không khớp."


if __name__ == "__main__":
    ours = ["DH9001", "DH9002", "DH9003", "DH9004", "DH9005"]
    carrier = ["DH9003", " dh9001", "DH9005", "DH9002", "DH9004 "]
    print("Ngày 11/11:", same_orders_v1(ours, carrier), same_orders_v2(ours, carrier), "|", reconcile_message(ours, carrier))
    print("Thiếu một đơn:", reconcile_message(ours, carrier[:4]))
    twice = ["DH9001", "DH9001", "DH9002"]
    print("Trùng số lần khác nhau:", same_orders_v1(twice, ["DH9001", "DH9002", "DH9002"]), same_orders_v2(twice, ["DH9001", "DH9002", "DH9002"]))
    print("Sai một mã:", reconcile_message(ours, ["DH9003", "DH9001", "DH9005", "DH9002", "DH9006"]))
    print("Hai bên chưa có đơn:", reconcile_message([], []))
    print("List của đơn vị vận chuyển giữ nguyên:", carrier)
