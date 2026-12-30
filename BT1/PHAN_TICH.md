# Phân tích và thiết kế: phiếu phản biện tự động

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `table_step` | Hàm nhận `(sales, k)` và bảng `[((sales, k), expected), ...]` | Danh sách rỗng nếu tất cả kết quả khớp | Danh sách chỉ số dòng bắt đầu từ 1 có kết quả sai hoặc hàm phát sinh lỗi |
| `compare_step` | Hàm cần kiểm tra, hàm đối chứng và danh sách `[(sales, k), ...]` | Số bộ mà kết quả của hàm kiểm tra bằng đối chứng | Tăng số sai khi hàm kiểm tra phát sinh lỗi; mỗi hàm nhận một bản sao danh sách |
| `side_effect_step` | Hàm cần kiểm tra và bảng biên | Danh sách rỗng nếu không đổi dữ liệu đầu vào | Chỉ số các dòng mà danh sách truyền vào bị đổi, kể cả khi lời gọi phát sinh lỗi |
| `decide` | Các dòng sai, số sai, tổng số bộ đối chiếu và các dòng có tác dụng phụ | `"giữ"` nếu ba bước đều sạch; `"loại bỏ"` nếu sai hơn một nửa bộ | `"sửa"` trong các trường hợp còn lại |
| `review` | Tên hàm, hàm cần kiểm tra, đối chứng, bảng biên và bộ đối chiếu | Danh sách đúng năm dòng gồm tên, kết quả B2, B3, tác dụng phụ và quyết định | Các lỗi của hàm được tính theo quy tắc tương ứng của B2/B3; không làm thay đổi bảng hay bộ dữ liệu gốc |

## 2. Bước 1: đọc hiểu bốn bản AI

| Bản | Từng dòng làm gì | Dự đoán vấp ở bước nào | Kết quả phiếu |
|---|---|---|---|
| A | Sắp xếp `sales` giảm dần ngay trên danh sách gốc rồi lấy `k` phần tử đầu. | B2 và B3 cho đúng kết quả, nhưng B4 phát hiện thay đổi dữ liệu ở các dòng 4, 5, 6. | B2 6/6, B3 sai 0/200, có tác dụng phụ; **sửa** |
| B | Sao chép danh sách, lặp `k` lần để lấy phần tử lớn nhất rồi xóa phần tử đó khỏi bản sao. | Khi `k` lớn hơn số mặt hàng, `max(rest)` lỗi; B2 dòng 5 và các bộ tương ứng ở B3 sai. | B2 5/6, B3 sai 54/200 bộ, không tác dụng phụ; **sửa** |
| C | Sắp xếp tăng dần rồi lấy lát cắt từ vị trí `-k` đến cuối. | Sai thứ tự kết quả ở B2 dòng 4 và 5; với `k = 0`, `[-0:]` lấy toàn bộ danh sách nên sai dòng 6. B3 cũng sai hơn nửa số bộ. | B2 3/6, B3 sai 128/200 bộ, không tác dụng phụ; **loại bỏ** |
| D | Sắp xếp giảm dần trên danh sách mới rồi lấy `k` phần tử đầu. | Không vấp ở B2, B3 hoặc B4. | B2 6/6, B3 sai 0/200, không tác dụng phụ; **giữ** |

## 3. Bản C: dòng 3 của bảng và lát cắt `[-0:]`

Ở dòng 3, đầu vào là `[5, 5, 5]`, `k = 2`. Bản C trả `[5, 5]`, trùng kết quả mong đợi do các số bằng nhau; riêng dòng này không phát hiện được lỗi sắp xếp tăng dần.

Trong Python, `-0` bằng `0`, nên `sales[-k:]` khi `k = 0` trở thành `sales[0:]`: trả về cả danh sách đã sắp xếp, không phải danh sách rỗng. Bản C do đó sai ở dòng 6 (`[3, 9]`, `k = 0`). Ngoài ra, khi sắp xếp tăng dần, lát cắt cuối lấy các giá trị lớn nhất nhưng vẫn giữ thứ tự tăng dần; vì vậy dòng 4 và dòng 5 cũng sai về thứ tự.

## 4. Giải thuật `side_effect_step` và lưu đồ

Với từng dòng của bảng, tạo một bản sao của `sales`, gọi hàm cần kiểm tra trên bản sao, rồi so sánh bản sao với dữ liệu ban đầu. Nếu khác, ghi chỉ số dòng. Bắt lỗi của hàm để vẫn thực hiện phép so sánh sau lời gọi; lỗi không ngăn phát hiện tác dụng phụ đã xảy ra trước đó.

```text
Bắt đầu
  |
  v
Khởi tạo danh sách dòng bị đổi
  |
  v
Còn dòng trong bảng? -- không --> Trả danh sách dòng bị đổi
  |
 có
  v
Sao chép sales và gọi hàm (nếu lỗi vẫn tiếp tục)
  |
  v
Danh sách bản sao có khác sales gốc?
  | có                         | không
  v                            v
Ghi chỉ số dòng                Bỏ qua
  \                            /
   ------> Xét dòng tiếp theo
```

## 5. Nhật ký giữ – sửa – loại bỏ

| Bản | Phần mã | Quyết định | Bằng chứng | Dòng sửa đề xuất |
|---|---|---|---|---|
| A | `sales.sort(reverse=True)` sắp xếp trực tiếp dữ liệu của bên gọi | Sửa | Có kết quả đúng nhưng làm đổi dữ liệu ở các dòng 4, 5, 6 | Dùng `sorted(sales, reverse=True)` để tạo danh sách mới |
| B | Lặp `k` lần và gọi `max(rest)` mà không chặn khi danh sách rỗng | Sửa | Lỗi khi `k > len(sales)`; bảng biên dòng 5 không đạt | Chỉ lặp tối đa số phần tử hiện có hoặc dùng lát cắt đã sắp xếp |
| C | `sorted(sales)[-k:]` | Loại bỏ | Sai thứ tự và sai trường hợp `k = 0`; B3 vượt ngưỡng sai hơn một nửa | Không giữ bản hiện tại; dùng cách chọn giảm dần của bản D |
| D | `sorted(sales, reverse=True)[:k]` | Giữ | Đạt cả bảng biên, đối chiếu ngẫu nhiên và kiểm tra tác dụng phụ | Không cần sửa |
