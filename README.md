# PhongHopKhongGiay - Hệ Thống Quản Lý Phòng Họp Không Giấy Tờ

## 1. Giới thiệu tổng quan

**PhongHopKhongGiay** là một hệ thống quản lý phòng họp doanh nghiệp toàn diện, được thiết kế để tự động hóa, tổ chức và ghi chép các hoạt động họp. Tên gọi "PhongHopKhongGiay" (Phòng Họp Không Giấy Tờ) nhấn mạnh vào phương pháp tiếp cận số hóa đầu tiên cho việc quản trị họp.

Đây là ứng dụng full-stack Django tích hợp khả năng NLP tiên tiến, nhận dạng giọng nói và tạo tài liệu thông minh để hợp lý hóa quy trình làm việc họp.

## 2. Đội ngũ phát triển

Dự án được nghiên cứu và phát triển bởi nhóm 22 gồm 3 thành viên:

- **Dương Minh Huy (nhóm trưởng)** - Xây dựng Backend & Tích hợp model AI
- **Vũ Nguyễn Minh Đức** - Thiết kế giao diện & Lập trình Frontend
- **Dương Quang Minh** - Thiết kế CSDL & Quản lý chất lượng

### Mục đích sử dụng chính:
- Tạo và quản lý lịch họp với quy trình phê duyệt
- Theo dõi điểm danh họp tự động
- Tạo biên bản họp tự động sử dụng AI và NLP
- Chuyển đổi giọng nói thành văn bản cho bản ghi âm họp
- Thông báo email và phê duyệt cho lãnh đạo
- Quản lý nhân viên và phòng ban
- Quản lý tài nguyên phòng họp

## 3. Công nghệ sử dụng

### Backend & Framework:
- **Django 5.2.4** - Web framework
- **Django Channels 4.3.2** - Hỗ trợ WebSocket cho tính năng thời gian thực
- **Django Celery Beat 2.8.1** - Lên lịch tác vụ
- **Python 3.x**

### Cơ sở dữ liệu:
- **SQL Server** (pyodbc) - Cơ sở dữ liệu chính
- **SQLite** (db.sqlite3) - Cơ sở dữ liệu thay thế/phát triển

### AI & NLP:
- **Google Generative AI (Gemini 2.5 Flash)** - Tóm tắt văn bản và tạo biên bản họp bằng AI
- **scikit-learn** - Học máy cho TF-IDF và phân cụm K-Means
- **underthesea** - Thư viện NLP tiếng Việt cho tokenization và POS tagging
- **SpeechRecognition 3.14.4** - Chuyển đổi giọng nói thành văn bản
- **SpeechBrain 1.0.3** - Xử lý giọng nói tiên tiến

### Xử lý âm thanh & phương tiện:
- **pydub** - Chuyển đổi file âm thanh (WAV sang MP3)
- **PyMuPDF (fitz)** - Đọc và trích xuất PDF
- **pdfkit** - Tạo PDF từ HTML

### Bảo mật & Xác thực:
- **bcrypt 5.0.0** - Hash mật khẩu
- **cryptography (Fernet)** - Mã hóa thông tin đăng nhập cơ sở dữ liệu

### Thư viện khác:
- **numpy** - Tính toán số học
- **aiohttp** - HTTP client bất đồng bộ
- **pyodbc** - Kết nối SQL Server
- **pandas** - Phân tích dữ liệu
- **email backend** - Thông báo email dựa trên SMTP

## 4. Tính năng nổi bật

### 1. Quản lý lịch họp (LichHop)
- Tạo lịch họp mới với tiêu đề, mô tả, ngày, giờ và địa điểm
- Chọn phòng ban, nhân viên và khách mời bên ngoài làm người tham gia
- Đánh dấu cuộc họp quan trọng để ưu tiên
- Hỗ trợ đính kèm file (tài liệu PDF)
- Quy trình phê duyệt họp với trạng thái chấp nhận/từ chối
- Danh sách xem: chờ phê duyệt, đã phê duyệt, bị từ chối
- Chỉnh sửa và xóa họp với dấu vết kiểm tra
- Chức năng tải lên file báo cáo

### 2. Thực hiện họp & Điểm danh (CuocHop)
- Tạo phiên họp liên kết với lịch đã phê duyệt
- Theo dõi điểm danh tự động (check-in/check-out)
- Tạo bảng điểm danh với dấu thời gian
- Xem trước CSV và xác thực dữ liệu

### 3. Biên bản họp thông minh (Bien Ban Tu Dong)
- **Tạo biên bản tự động**: Sử dụng AI để trích xuất điểm chính từ nội dung họp
- **Phân loại dựa trên NLP**: Tự động phân loại nội dung thành:
  - Quyết định (✅ Quyết định)
  - Hành động (📌 Hành động)
  - Vấn đề (⚠️ Vấn đề)
  - Ưu tiên (⭐ Ưu tiên)
  - Thông tin (ℹ️ Thông tin)
- **Tăng cường AI**: API Google Gemini cải thiện và tạo kết luận, khuyến nghị
- **NLP ý kiến**: Phân tích ý kiến người nói với phân tích cảm xúc
- **Xuất PDF**: Tạo PDF biên bản họp chuyên nghiệp với các phần được định dạng:
  - Thông tin họp (tiêu đề, ngày, giờ, địa điểm)
  - Người tham gia và chủ tọa
  - Các điểm chính
  - Tóm tắt chính
  - Ý kiến người tham gia
  - Các mục hành động và giải pháp
  - Kết luận và khuyến nghị

### 4. Chuyển đổi giọng nói thành văn bản & Xử lý âm thanh (SpeechToText)
- Lắng nghe micro thời gian thực với thời gian chờ
- Ghi âm và chuyển đổi file âm thanh (WAV → MP3)
- Nhận dạng giọng nói từ file âm thanh đã tải lên
- Hỗ trợ tiếng Việt
- Tích hợp Google Speech Recognition API
- Xử lý lỗi cho chất lượng âm thanh kém

### 5. Quản trị & Quản lý người dùng (Admin)

**Quản lý người dùng:**
- Tạo và xóa tài khoản người dùng
- Quản lý mật khẩu với hash
- Chức năng đặt lại mật khẩu
- Khóa/mở khóa tài khoản
- Kiểm soát truy cập dựa trên vai trò

**Quản lý nhân sự:**
- Hồ sơ nhân viên với ID nhân viên tự động tạo
- Phân công phòng ban
- Quản lý email
- Lọc nhân viên theo phòng ban
- Chỉ định lãnh đạo/quản lý

**Quản lý phòng ban:**
- Tạo và quản lý phòng ban
- Theo dõi số lượng nhân viên
- Cấu trúc phân cấp phòng ban

**Quản lý phòng họp:**
- Đăng ký phòng họp
- Theo dõi tình trạng phòng
- Quản lý trạng thái phòng

### 6. Tính năng bảo mật
- Xác thực dựa trên phiên
- Decorator đăng nhập tùy chỉnh với xác thực phiên
- Hash mật khẩu sử dụng bcrypt
- Mã hóa thông tin đăng nhập cơ sở dữ liệu sử dụng Fernet
- Bảo vệ CSRF trên các yêu cầu POST
- Hệ thống quyền dựa trên vai trò

## 5. Hướng dẫn cài đặt (Dành cho nhà phát triển)

### Yêu cầu tiên quyết:
- Python 3.8+
- SQL Server (với cơ sở dữ liệu: PhongHopKhongGiay)
- Môi trường ảo

### Các bước cài đặt:

1. **Clone và thiết lập môi trường ảo:**
   ```bash
   # Cài đặt các phụ thuộc
   pip install -r requirements.txt
   ```

2. **Cấu hình cơ sở dữ liệu:**
   - Chỉnh sửa `PhongHopKhongGiay/db_config.json` với chi tiết SQL Server của bạn:
     - `server`: Tên instance SQL Server
     - `db`: Tên cơ sở dữ liệu
     - `username`: Tên người dùng SQL Server
     - `password`: Mật khẩu đã mã hóa (sử dụng lớp Security để mã hóa)

3. **Thiết lập môi trường:**
   - Đặt `THEKEY` trong settings cho mã hóa (khóa Fernet)
   - Cấu hình khóa API Gemini trong settings.py:
     ```python
     GEMINI_API_KEY = "your-api-key-here"
     ```
   - Cấu hình cài đặt email cho thông báo Gmail

4. **Chạy migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Tạo superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Chạy máy chủ phát triển:**
   ```bash
   python manage.py runserver
   ```

### Điểm truy cập:
- Trang chủ/Dashboard: `http://localhost:8000/`
- Bảng quản trị: `http://localhost:8000/admin/`
- Lịch họp: `http://localhost:8000/lich-hop/`
- Quản lý họp: `http://localhost:8000/cuoc-hop/`
- Chuyển đổi giọng nói: `http://localhost:8000/speech-to-text/`

### Cấu trúc dự án:
```
PhongHopKhongGiay/
├── Admin/                    # Module quản trị
├── LichHop/                  # Quản lý lịch họp
├── CuocHop/                  # Thực hiện họp & biên bản
├── SpeechToText/             # Nhận dạng giọng nói
├── TrangChu/                 # Trang chủ/Dashboard
├── PhongHopKhongGiay/        # Cấu hình dự án chính
├── static/                   # CSS, JavaScript, hình ảnh
├── media/                    # File đã tải lên
├── requirements.txt          # Phụ thuộc Python
├── manage.py                 # Script quản lý Django
└── db.sqlite3               # Cơ sở dữ liệu SQLite
```


