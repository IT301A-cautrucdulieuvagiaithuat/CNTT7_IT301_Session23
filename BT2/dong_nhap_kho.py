"""Đọc phiếu nhập kho trên KiotViet và bảng test cho các dòng phải báo lỗi."""

import re


MESSAGES = [
    "dòng phải có 3 cột",
    "mã hàng không hợp lệ",
    "số lượng phải là số nguyên",
    "số lượng phải lớn hơn 0",
    "đơn giá phải là số nguyên",
]

ERROR_CASES = [
    ("SP01;5", MESSAGES[0]),
    ("SP02;1;2;3", MESSAGES[0]),
    ("SP1;5;20", MESSAGES[1]),
    ("AB01;2;10", MESSAGES[1]),
    ("SP01;x;20", MESSAGES[2]),
    ("SP02;-1;10", MESSAGES[2]),
    ("SP03;0;10", MESSAGES[3]),
    ("SP04;00;10", MESSAGES[3]),
    ("SP05;2;x", MESSAGES[4]),
    ("SP06;3;-1", MESSAGES[4]),
]


def parse_line(line):
    """Đọc dòng "mã;số lượng;đơn giá" thành (mã, số lượng, đơn giá); dòng sai thì báo ValueError với lời báo trong MESSAGES."""
    columns = line.split(";")
    if len(columns) != 3:
        raise ValueError(MESSAGES[0])

    code, quantity_text, price_text = (column.strip() for column in columns)
    code = code.upper()
    if re.fullmatch(r"SP[0-9]{2}", code) is None:
        raise ValueError(MESSAGES[1])
    if re.fullmatch(r"[0-9]+", quantity_text) is None:
        raise ValueError(MESSAGES[2])

    quantity = int(quantity_text)
    if quantity <= 0:
        raise ValueError(MESSAGES[3])
    if re.fullmatch(r"[0-9]+", price_text) is None:
        raise ValueError(MESSAGES[4])

    return code, quantity, int(price_text)


def read_receipt(lines):
    """Đọc cả phiếu: trả (list dòng hợp lệ đã đọc, list "dòng k: <lời báo lỗi>"); một dòng sai không làm dừng các dòng sau."""
    items = []
    errors = []
    for line_number, line in enumerate(lines, start=1):
        try:
            items.append(parse_line(line))
        except ValueError as error:
            errors.append(f"dòng {line_number}: {error}")
    return items, errors


def check_error_table(cases):
    """List số thứ tự (từ 1) các dòng (line, text) KHÔNG đạt: parse_line không báo ValueError, hoặc lời báo khác text."""
    failed_rows = []
    for row_number, (line, expected_text) in enumerate(cases, start=1):
        try:
            parse_line(line)
        except ValueError as error:
            if str(error) != expected_text:
                failed_rows.append(row_number)
        else:
            failed_rows.append(row_number)
    return failed_rows


def coverage(cases):
    """Từ điển lời báo lỗi → số dòng của bảng chờ lời báo đó, đủ cả năm lời báo của MESSAGES."""
    counts = {message: 0 for message in MESSAGES}
    for _, expected_text in cases:
        if expected_text in counts:
            counts[expected_text] += 1
    return counts


if __name__ == "__main__":
    receipt = ["SP01;5;20", " sp07 ; 12 ; 0", "SP02;0;15", "SP3;4;10", "SP04;ba;10", "SP05;2", "SP06;3;x"]
    items, errors = read_receipt(receipt)
    print(items)
    for error in errors:
        print(error)
    print("Bảng lỗi của bạn:", len(ERROR_CASES), "dòng, không đạt:", check_error_table(ERROR_CASES))
    print(sorted(coverage(ERROR_CASES).values()))
