# Selenium WebOnline - Kiểm thử đăng nhập Guru99 Bank

Dự án tự động kiểm thử chức năng đăng nhập trên website demo Guru99 Bank bằng
Python, Selenium WebDriver và pytest. Test case được đọc từ
`Source_Code/data_test.csv`; sau mỗi lần chạy, kết quả thực tế và trạng thái
được ghi lại vào file CSV này.

## 1. Công nghệ và yêu cầu

- Windows 10/11 và PowerShell.
- Python 3.10 trở lên (khuyến nghị Python 3.12).
- Google Chrome đã cài đặt.
- Kết nối Internet để cài thư viện, mở website demo và để Selenium Manager
  tải ChromeDriver nếu máy chưa có driver phù hợp.
- Các thư viện Python được khai báo trong `requirements.txt`:
  - `pytest==9.2.0`
  - `selenium==4.54.0`

Không cần cài ChromeDriver thủ công. Selenium Manager tự tìm hoặc tải phiên bản
phù hợp khi khởi tạo Chrome lần đầu.

## 2. Lấy mã nguồn

Nếu đã có mã nguồn trên máy, mở PowerShell tại thư mục gốc dự án — thư mục chứa
`README.md`, `requirements.txt` và `pytest.ini`.

Nếu chưa tải dự án, clone repository rồi chuyển vào thư mục vừa tạo:

```powershell
git clone https://github.com/vanhien-286/Selenium-.git
cd Selenium-
```

## 3. Tạo và bật môi trường ảo

Kiểm tra Python Launcher và phiên bản Python:

```powershell
py --version
py -0p
```

Tạo môi trường ảo từ thư mục gốc dự án:

```powershell
py -3 -m venv .venv
```

Bật môi trường ảo trong PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Khi bật thành công, tên môi trường thường xuất hiện ở đầu dấu nhắc, ví dụ
`(.venv) PS E:\...\selenium>`.

Nếu PowerShell chặn chạy script kích hoạt, chỉ cho phép trong cửa sổ hiện tại
rồi thử bật lại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Thiết lập này chỉ áp dụng cho cửa sổ PowerShell đang mở. Khi xong, có thể tắt
môi trường ảo bằng:

```powershell
deactivate
```

### Nếu dự án đã có môi trường ảo tên `venv`

Tên môi trường trong đường dẫn phải đúng với tên thư mục thực tế. Nếu thư mục
gốc đã có `venv` và bạn muốn dùng lại, không cần tạo `.venv`; hãy bật môi
trường đó bằng:

```powershell
.\venv\Scripts\Activate.ps1
```

Các lệnh phía dưới dùng `.venv` làm tên chuẩn. Với môi trường hiện có tên
`venv`, thay `.\.venv\Scripts\python.exe` bằng `.\venv\Scripts\python.exe`.

## 4. Cài đặt thư viện

Thực hiện từ thư mục gốc dự án sau khi bật môi trường ảo:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Kiểm tra các thư viện đã cài:

```powershell
python -m pip show pytest selenium
```

Nếu không muốn bật môi trường ảo, có thể gọi trực tiếp Python nằm trong đó:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 5. Chạy kiểm thử

Các lệnh trong phần này chạy từ thư mục gốc dự án.

Chạy tất cả test case:

```powershell
python .\Source_Code\Test_scripts.py
```

Chạy một test case theo mã, ví dụ `TC_LOGIN_008`:

```powershell
python .\Source_Code\Test_scripts.py -k TC_LOGIN_008
```

Chạy nhiều test case cùng lúc:

```powershell
python .\Source_Code\Test_scripts.py -k "TC_LOGIN_002 or TC_LOGIN_003"
```

Nếu không bật môi trường ảo, gọi trực tiếp Python của môi trường:

```powershell
.\.venv\Scripts\python.exe .\Source_Code\Test_scripts.py
.\.venv\Scripts\python.exe .\Source_Code\Test_scripts.py -k TC_LOGIN_008
```

Có thể kiểm tra danh sách test được pytest nhận diện mà không khởi chạy Chrome:

```powershell
python -m pytest --collect-only -q .\Source_Code\Test_scripts.py
```

### Chạy khi PowerShell đang ở `Source_Code`

Nếu đã bật môi trường ảo:

```powershell
python .\Test_scripts.py
python .\Test_scripts.py -k TC_LOGIN_008
```

Nếu chưa bật môi trường ảo, từ thư mục `Source_Code` gọi Python ở thư mục gốc:

```powershell
..\.venv\Scripts\python.exe .\Test_scripts.py
```

Với môi trường tên `venv`, thay đường dẫn trên bằng:

```powershell
..\venv\Scripts\python.exe .\Test_scripts.py
```

## 6. Tuỳ chỉnh thời gian và xem kết quả

Mỗi test case mở một cửa sổ Chrome riêng. Sau khi hoàn tất, Chrome được đóng,
kết quả được ghi vào CSV và chương trình chờ 2 giây trước khi chạy case tiếp
theo. Có thể đặt thời gian giữ Chrome sau test và thời gian chờ giữa các test
trong PowerShell:

```powershell
$env:SELENIUM_OBSERVE_SECONDS = "5"
$env:SELENIUM_BETWEEN_TESTS_SECONDS = "3"
python .\Source_Code\Test_scripts.py
```

Để hiển thị danh sách test case cùng trạng thái/kết quả gần nhất:

```powershell
python .\Source_Code\read.py
```

Trạng thái và kết quả được ghi vào `Source_Code/data_test.csv`. Hãy đóng CSV
trong Excel/WPS trước khi chạy để tránh ứng dụng khác khoá file. Vì CSV được
cập nhật sau khi chạy, hãy xem lại thay đổi của file trước khi commit.

## 7. Cấu trúc dự án

```text
selenium/
├── README.md
├── requirements.txt
├── pytest.ini
└── Source_Code/
    ├── conftest.py
    ├── data_test.csv
    ├── read.py
    └── Test_scripts.py
```

- `Source_Code/Test_scripts.py`: cấu hình Selenium, tải test case và thực
  hiện các kiểm tra.
- `Source_Code/data_test.csv`: mô tả, dữ liệu và expected result của test case;
  đồng thời lưu actual result và trạng thái sau khi chạy.
- `Source_Code/conftest.py`: tuỳ chỉnh hiển thị kết quả pytest và cập nhật CSV.
- `Source_Code/read.py`: in bảng test case và kết quả gần nhất trong terminal.
- `requirements.txt`: danh sách thư viện Python cần cài.

## 8. Đóng góp của các thành viên

Nhóm có 5 thành viên. Bảng dưới đây là mẫu phân công theo hạng mục của dự án;
hãy thay `Thành viên 1` đến `Thành viên 5` bằng họ tên thật và điều chỉnh nội
dung cho khớp với đóng góp thực tế của nhóm.

| Thành viên                | Đóng góp                                                                   |
| ------------------------- | -------------------------------------------------------------------------- |
| Thành viên 1 - `<họ tên>` | Phân tích yêu cầu, xây dựng danh sách test case và expected result.        |
| Thành viên 2 - `<họ tên>` | Xây dựng test tự động Selenium cho luồng đăng nhập và kiểm tra phản hồi.   |
| Thành viên 3 - `<họ tên>` | Bổ sung kiểm thử giao diện đăng nhập, nút Reset và che mật khẩu.           |
| Thành viên 4 - `<họ tên>` | Tích hợp pytest, đọc dữ liệu CSV và lưu actual result/trạng thái kiểm thử. |
| Thành viên 5 - `<họ tên>` | Kiểm tra chạy thử, chuẩn bị hướng dẫn cài đặt và tài liệu dự án.           |

## 9. Lưu ý

Website Guru99 là môi trường demo công khai; có thể thay đổi hoặc không phản hồi
ổn định. Cần có Internet khi chạy. Kết quả `Pass` nghĩa là phản hồi quan sát
được phù hợp với expected result trong CSV. Không dùng tài khoản hoặc dữ liệu
nhạy cảm thật trên website demo.
