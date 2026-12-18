"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # dict lưu số lượt còn lại theo mã chuẩn hóa: tra cứu/cập nhật O(1) trung bình
        self._remaining = {}
        # set lưu cặp (khách, mã) đã áp dụng: kiểm tra trùng lặp O(1) trung bình
        self._used = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        code_norm = normalize(code)
        if code_norm in self._remaining:
            return f"Mã đã tồn tại: {code_norm}"
        if not isinstance(max_uses, int) or isinstance(max_uses, bool) or max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"
        self._remaining[code_norm] = max_uses
        return f"Đã thêm mã {code_norm} ({max_uses} lượt)"

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        cust_norm = normalize(customer)
        code_norm = normalize(code)
        # Thứ tự kiểm tra bắt buộc: (1) tồn tại mã -> (2) khách đã dùng -> (3) còn lượt
        if code_norm not in self._remaining:
            return f"Mã không tồn tại: {code_norm}"
        if (cust_norm, code_norm) in self._used:
            return f"{cust_norm} đã dùng mã {code_norm}"
        if self._remaining[code_norm] <= 0:
            return f"Mã {code_norm} đã hết lượt"

        self._remaining[code_norm] -= 1
        self._used.add((cust_norm, code_norm))
        return f"Áp dụng {code_norm} cho {cust_norm} (còn {self._remaining[code_norm]} lượt)"

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        code_norm = normalize(code)
        return self._remaining.get(code_norm, -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
