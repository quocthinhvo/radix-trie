# Ứng Dụng Từ Điển (Radix Trie Dictionary)

Đây là ứng dụng từ điển Tiếng Anh hoạt động trên Desktop, được phát triển bằng ngôn ngữ Python với thư viện giao diện PyQt6. Điểm đặc biệt của ứng dụng là sử dụng cấu trúc dữ liệu **Radix Trie** (hay Patricia Trie) làm chỉ mục lưu trữ từ vựng, giúp tối ưu hóa không gian bộ nhớ bằng cách gộp các tiền tố (prefix) chung lại với nhau.

## Yêu Cầu Hệ Thống

* **Hệ điều hành**: Windows 10/11 (Ứng dụng sử dụng Native UI component mặc định của máy).
* **Ngôn ngữ**: Python 3.8+
* **Thư viện giao diện**: PyQt6

Nếu bạn chưa cài đặt PyQt6, có thể cài đặt thông qua `pip`:
```powershell
pip install PyQt6
```

## Hướng Dẫn Khởi Chạy

Mở Command Prompt hoặc PowerShell tại thư mục mã nguồn (`h:\Code\radix-trie`), sau đó chạy lệnh sau:
```powershell
python main.py
```
Ứng dụng sẽ mở lên với hai khung chính:
1. **Khung bên trái**: Là nơi bạn nhập từ, nhập nghĩa, thao tác các nút nhấn, và xem `Operation Logs` (các tiến trình đang diễn ra đằng sau của thuật toán).
2. **Khung bên phải**: Hiển thị trực quan cấu trúc dữ liệu Radix Trie dạng cây (Tree Structure), sẽ cập nhật tự động ngay khi dữ liệu thay đổi.

## Hướng Dẫn Sử Dụng (Thao Tác Dữ Liệu)

### 1. Thêm từ mới (Add)
* Nhập một từ tiếng anh vào ô **Word**.
* Nhập nghĩa của từ đó vào ô **Meaning**.
* Nhấn nút **Add**.
* Trực quan dữ liệu: 
  * Nếu bạn nhập từ `apple` (quả táo), bạn sẽ thấy trên cây xuất hiện gốc `apple`.
  * Nếu bạn tiếp tục nhập `application` (ứng dụng), thuật toán Radix Trie sẽ tự động tiến hành TÁCH node `apple` thành `appl -> e` và `appl -> ication` để tối ưu hóa bộ nhớ phần tiền tố chung `appl`. Bạn có thể quan sát sự biến đổi này ngay trên cây và xem mô tả bằng chữ trong ô Logs.

### 2. Tra cứu từ (Search)
* Nhập từ cần tra vào ô **Word**.
* Dọn trống ô **Meaning**.
* Nhấn nút **Search**.
* Ứng dụng sẽ tìm kiếm dọc theo cây Radix Trie và trả về kết quả vào ô Meaning nếu tìm thấy. Log thuật toán sẽ hiển thị các bước duyệt nhánh (ví dụ: khớp tiền tố `appl`, sau đó khớp đuôi `e`,...).

### 3. Xóa một từ (Delete)
* Nhập từ cần xóa vào ô **Word** và nhấn **Delete**.
* Trực quan dữ liệu: 
  * Hãy xóa thử từ `apple`. Cây chỉ còn lại từ `application`. 
  * Thuật toán Radix Trie thực hiện việc gộp ngược nhánh (Merge/Prune): Khi nhánh `e` bị xóa, nó kéo theo việc node gốc phía trên là `appl` chỉ còn giữ lại một nhánh duy nhất là `ication`. Để bảo toàn tính chất tối ưu, thuật toán tự động GỘP `appl` và `ication` trở lại thành một dòng chữ liền mạch `application`. Toàn bộ quá trình GỘP này cũng sẽ hiện trực tiếp trên màn hình cây!