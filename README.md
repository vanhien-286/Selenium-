# Selenium WebOnline - Kiểm thử đăng nhập Guru99 Bank

Dự án dùng Selenium và pytest để chạy 15 testcase đăng nhập được đọc từ
`Source_Code/data_web.csv`.

## Yêu cầu

- Python 3.10 trở lên (khuyến nghị Python 3.12).
- Google Chrome đã cài đặt.
- Kết nối Internet khi cài thư viện và chạy kiểm thử.

Selenium Manager sẽ tự tìm hoặc tải ChromeDriver phù hợp khi chạy lần đầu;
không cần tải ChromeDriver thủ công.

## Cài đặt trên Windows

Mở PowerShell tại thư mục dự án vừa clone:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Chạy kiểm thử

Chạy toàn bộ 15 testcase bằng Chrome có giao diện:

```powershell
.\.venv\Scripts\python.exe .\Source_Code\test_login_online.py
```

Các lệnh trên dùng đường dẫn tính từ thư mục gốc dự án (thư mục chứa
`README.md`).

Muốn giữ cửa sổ Chrome lâu hơn sau mỗi testcase, đặt số giây trước khi chạy:

```powershell
$env:SELENIUM_OBSERVE_SECONDS = "5"
.\.venv\Scripts\python.exe .\Source_Code\test_login_online.py
```

Nếu đã kích hoạt `venv` và terminal đang ở `Source_Code`, dùng:

```powershell
$env:SELENIUM_OBSERVE_SECONDS = "5"
python .\test_login_online.py
```

Hoặc chạy một dòng trong PowerShell (dấu `;` ngăn cách hai lệnh):

```powershell
$env:SELENIUM_OBSERVE_SECONDS = "5"; python .\test_login_online.py -k TC_LOGIN_008
```

Có thể chạy riêng một testcase, ví dụ:

```powershell
.\.venv\Scripts\python.exe .\Source_Code\test_login_online.py -k TC_LOGIN_008
```

Nếu đã kích hoạt môi trường ảo và terminal đang ở thư mục `Source_Code`, dùng:

```powershell
python .\test_login_online.py -k TC_LOGIN_008
```

Trong PowerShell không chạy file Python chỉ bằng tên file; cần gọi `python`
hoặc dùng đường dẫn tương đối bắt đầu bằng `.\`.

## Kết quả

URL và thông tin đăng nhập dùng cho các testcase được cấu hình trong
`Source_Code/test_login_online.py`. File `Source_Code/data_web.csv` chỉ chứa
dữ liệu mô tả testcase; sau khi chạy, cột `Actual Result` và `Status` trong
chính file này được cập nhật cho những testcase vừa chạy.
Đóng `data_web.csv` trong WPS/Excel trước khi chạy để các ứng dụng này không
khóa file và ngăn pytest ghi kết quả.
Sau mỗi testcase, Chrome được đóng, kết quả được ghi ngay vào CSV, rồi chương
trình chờ 2 giây mới mở testcase tiếp theo. Có thể đổi thời gian chờ bằng:

```powershell
$env:SELENIUM_BETWEEN_TESTS_SECONDS = "5"
```

Để in dữ liệu testcase cùng trạng thái và kết quả thực tế gần nhất:

```powershell
python .\Source_Code\read.py
```

Nếu terminal đang ở thư mục `Source_Code`, dùng:

```powershell
python .\read.py
```

Trước khi chạy, danh sách testcase cùng mô tả được hiển thị một lần. Mỗi testcase
hiện `[TC_LOGIN_001] ...` khi bắt đầu; sau khi Chrome đóng và CSV được cập nhật,
pytest in `PASSED` hoặc `FAILED`. Traceback dài bị ẩn và cuối lượt chạy có tổng kết.
Sau dòng `BẮT ĐẦU QUÁ TRÌNH KIỂM THỬ`, chương trình chờ 1,5 giây rồi chờ thêm
1 giây trước khi hiển thị testcase đầu tiên.

Guru99 là website demo công khai, nên phản hồi có thể thay đổi hoặc không ổn
định. Pass nghĩa là kết quả thực tế khớp với kỳ vọng của testcase, không chỉ
đơn giản là đăng nhập thành công.
