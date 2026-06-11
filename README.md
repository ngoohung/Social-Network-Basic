# 🌐 Social Network Basic

Một dự án mạng xã hội cơ bản được xây dựng bằng **FastAPI**, **FastAPI Users**, **SQLAlchemy Async**, **SQLite**, **ImageKit** và **Streamlit**. Dự án mô phỏng các chức năng cốt lõi của một nền tảng mạng xã hội như đăng ký tài khoản, đăng nhập, đăng bài viết kèm hình ảnh/video và xem bảng tin.

---

## 📌 Tính năng chính

### 👤 Quản lý người dùng

- Đăng ký tài khoản
- Đăng nhập bằng JWT Authentication
- Xác thực người dùng
- Quản lý phiên đăng nhập an toàn

### 📝 Quản lý bài viết

- Đăng bài viết kèm nội dung (caption)
- Upload hình ảnh hoặc video
- Lưu trữ media trên ImageKit CDN
- Hiển thị danh sách bài viết (Feed)

### 🎨 Giao diện người dùng

- Xây dựng bằng Streamlit
- Giao diện đơn giản, dễ sử dụng
- Hỗ trợ đăng nhập, đăng ký và đăng bài

---

## 🛠️ Công nghệ sử dụng

### Backend

- FastAPI
- FastAPI Users
- SQLAlchemy Async
- SQLite
- Uvicorn

### Frontend

- Streamlit

### Lưu trữ media

- ImageKit

### Thư viện hỗ trợ

- Python Dotenv
- AioSQLite
- Pydantic

---

## 📂 Cấu trúc dự án

```bash
Social-Network-Basic/
│
├── app/
│   ├── app.py          # Khởi tạo FastAPI và các API endpoint
│   ├── db.py           # Cấu hình cơ sở dữ liệu và model
│   ├── user.py         # Cấu hình xác thực người dùng
│   ├── schemas.py      # Pydantic Schema
│   └── images.py       # Tích hợp ImageKit
│
├── frontend.py         # Giao diện Streamlit
├── main.py             # Điểm khởi chạy ứng dụng
├── test.db             # Cơ sở dữ liệu SQLite
├── .env.example
├── pyproject.toml
└── README.md
```

---

## ⚙️ Cài đặt dự án

### 1. Clone source code

```bash
git clone https://github.com/your-username/social-network-basic.git
cd social-network-basic
```

### 2. Tạo môi trường ảo

```bash
uv venv
```

Kích hoạt môi trường:

```bash
.venv\Scripts\activate
```

### 3. Cài đặt thư viện

```bash
uv sync
```

Hoặc:

```bash
pip install -r requirements.txt
```

---

## 🔑 Cấu hình biến môi trường

Tạo file `.env`

```env
IMAGE_PRIVATE_KEY=your_imagekit_private_key
```

---

## 🚀 Chạy Backend

```bash
python main.py
```

Hoặc:

```bash
uvicorn app.app:app --reload
```

Sau khi chạy thành công:

```text
http://localhost:8000
```

Tài liệu API Swagger:

```text
http://localhost:8000/docs
```

---

## 💻 Chạy Frontend

```bash
streamlit run frontend.py
```

Sau khi chạy:

```text
http://localhost:8501
```

---

## 🔐 Xác thực người dùng

Dự án sử dụng:

- JWT Authentication
- Bearer Token
- FastAPI Users

Các API chính:

| Phương thức | Endpoint        |
| ----------- | --------------- |
| POST        | /auth/register  |
| POST        | /auth/jwt/login |
| GET         | /users/me       |

---

## 📸 Quy trình đăng bài

1. Người dùng đăng ký tài khoản.
2. Đăng nhập để nhận JWT Token.
3. Upload hình ảnh hoặc video.
4. Media được lưu trên ImageKit.
5. Thông tin bài viết được lưu vào SQLite.
6. Bài viết xuất hiện trên bảng tin (Feed).

---

## 📚 Mục tiêu học tập

Dự án giúp làm quen với:

- Xây dựng RESTful API bằng FastAPI.
- JWT Authentication.
- SQLAlchemy Async.
- Quản lý người dùng với FastAPI Users.
- Upload và lưu trữ file trên Cloud.
- Kết nối Backend và Frontend.
- Xây dựng ứng dụng mạng xã hội cơ bản.

---

## 🔮 Hướng phát triển

Các tính năng có thể bổ sung trong tương lai:

- ❤️ Like bài viết
- 💬 Bình luận
- 👥 Theo dõi người dùng
- 🔍 Tìm kiếm bài viết
- 🔔 Thông báo
- 🐘 PostgreSQL
- 🐳 Docker
- ☁️ Triển khai trên Render, Railway hoặc AWS

---

⭐ Đây là dự án được thực hiện nhằm mục đích học tập và thực hành các công nghệ Backend hiện đại với FastAPI.
