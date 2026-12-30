# Phân tích và thiết kế: đọc phiếu nhập kho và bảng test báo lỗi

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về hoặc lỗi trong các bẫy |
|---|---|---|---|
| `parse_line` | Một chuỗi theo dạng `mã;số lượng;đơn giá` | Bộ `(mã viết hoa, số lượng int, đơn giá int)` | `ValueError` với đúng thông báo đầu tiên theo thứ tự kiểm tra |
| `read_receipt` | Danh sách các chuỗi dòng phiếu | Bộ gồm danh sách mặt hàng hợp lệ và danh sách lỗi | Một dòng sai được ghi thành `"dòng k: <thông báo>"`; vẫn tiếp tục đọc các dòng sau |
| `check_error_table` | Danh sách `(line, expected_message)` | Danh sách rỗng nếu mọi ca đều báo đúng | Chỉ số dòng bắt đầu từ 1 nếu không báo `ValueError` hoặc thông báo khác mong đợi |
| `coverage` | Bảng các ca lỗi | Từ điển gồm đủ năm thông báo và số ca chờ từng thông báo | Thông báo lạ không tạo khóa mới; thông báo hợp lệ chưa xuất hiện có số đếm 0 |

## 2. Giải thuật `parse_line` và lưu đồ

Tách chuỗi bằng dấu chấm phẩy và kiểm tra đúng ba cột. Cắt khoảng trắng hai đầu của từng cột; chuẩn hóa mã thành chữ hoa. Kiểm tra lần lượt mã có dạng `SP` cộng hai chữ số, số lượng là số nguyên không âm theo cú pháp chữ số, số lượng lớn hơn 0, rồi đơn giá là số nguyên không âm. Sau đó chuyển hai số sang `int` và trả kết quả.

```text
Bắt đầu
  |
  v
Tách theo dấu ; -- không đủ/ thừa 3 cột --> ValueError: dòng phải có 3 cột
  |
 đúng 3 cột
  v
Mã SP + 2 chữ số? -- không --> ValueError: mã hàng không hợp lệ
  |
 có
  v
Số lượng là chữ số? -- không --> ValueError: số lượng phải là số nguyên
  |
 có
  v
Số lượng > 0? -- không --> ValueError: số lượng phải lớn hơn 0
  |
 có
  v
Đơn giá là chữ số? -- không --> ValueError: đơn giá phải là số nguyên
  |
  v
Trả (mã viết hoa, số lượng int, đơn giá int)
```

## 3. Thiết kế bảng `ERROR_CASES`

| Dòng phiếu | Kiểu sai | Lời báo chờ đợi | Vì sao các kiểm tra trước không báo |
|---|---|---|---|
| `SP01;5` | Thiếu cột | Dòng phải có 3 cột | Không có đủ ba cột để kiểm tra các trường |
| `SP02;1;2;3` | Thừa cột | Dòng phải có 3 cột | Số cột được kiểm tra đầu tiên |
| `SP1;5;20` | Mã thiếu chữ số | Mã hàng không hợp lệ | Đã có đúng ba cột |
| `AB01;2;10` | Mã không bắt đầu bằng SP | Mã hàng không hợp lệ | Đã có đúng ba cột |
| `SP01;x;20` | Số lượng không phải số | Số lượng phải là số nguyên | Cột và mã hợp lệ |
| `SP02;-1;10` | Số lượng âm không hợp lệ theo cú pháp số nguyên dương | Số lượng phải là số nguyên | Cột và mã hợp lệ; dấu âm không thuộc chuỗi chữ số được chấp nhận |
| `SP03;0;10` | Số lượng bằng 0 | Số lượng phải lớn hơn 0 | Số lượng có cú pháp số nguyên hợp lệ |
| `SP04;00;10` | Số lượng bằng 0 có số 0 đầu | Số lượng phải lớn hơn 0 | Chuyển thành số nguyên vẫn bằng 0 |
| `SP05;2;x` | Đơn giá không phải số | Đơn giá phải là số nguyên | Cột, mã và số lượng hợp lệ |
| `SP06;3;-1` | Đơn giá âm không hợp lệ theo cú pháp số nguyên không âm | Đơn giá phải là số nguyên | Các kiểm tra cột, mã và số lượng đều qua |

## 4. Ba dòng của bảng viết bằng pytest

Ba ca đại diện sau đây có thể đặt trong `pytest.mark.parametrize`:

```python
("SP01;5", MESSAGES[0])
("SP1;5;20", MESSAGES[1])
("SP01;0;20", MESSAGES[3])
```

Chúng lần lượt xác nhận lỗi số cột, lỗi mã hàng và phân biệt số lượng nguyên hợp lệ về cú pháp nhưng không lớn hơn 0.

## 5. Một bản viết sai thứ tự kiểm tra và dòng bắt được nó

Nếu kiểm tra số lượng trước mã hàng, đầu vào `"AB1;x;y"` sẽ báo lỗi số lượng thay vì lỗi mã. Test `test_thu_tu_kiem_tra` bắt lỗi này: mã sai phải được báo trước, do đó thông báo mong đợi là `MESSAGES[1]` (`"mã hàng không hợp lệ"`).
