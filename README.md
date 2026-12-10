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

Sau khi chạy, kết quả thực tế được ghi vào
`Source_Code/test_result.csv`, gồm mã testcase, trạng thái Pass/Fail,
kết quả quan sát được và chi tiết lỗi nếu có. Mỗi lần chạy sẽ ghi đè kết quả
của lần chạy trước. File này được loại khỏi GitHub vì là kết quả sinh ra tại
máy chạy; mỗi người chạy sẽ tự tạo kết quả của mình.

Guru99 là website demo công khai, nên phản hồi có thể thay đổi hoặc không ổn
định. Pass nghĩa là kết quả thực tế khớp với kỳ vọng của testcase, không chỉ
đơn giản là đăng nhập thành công.
