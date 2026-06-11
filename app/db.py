from collections.abc import AsyncGenerator
# AsyncGenerator dùng để khai báo kiểu dữ liệu cho hàm yield
from datetime import datetime
import uuid
# uuid được sử dụng để tạo ra các giá trị UUID (Universally Unique Identifier)
# duy nhất cho mỗi bài đăng trong cơ sở dữ liệu

from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
# UUID là một kiểu dữ liệu đặc biệt trong PostgreSQL được sử dụng để lưu trữ các giá trị UUID.
# Nó cung cấp một cách hiệu quả để lưu trữ và truy vấn các giá trị UUID trong cơ sở dữ liệu PostgreSQL.
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
# AsyncSession là một lớp trong SQLAlchemy được sử dụng để quản lý các phiên làm việc với cơ sở dữ liệu một cách bất đồng bộ.
# Nó cung cấp các phương thức để thực hiện các thao tác như truy vấn, thêm, sửa, xóa dữ liệu trong cơ sở dữ liệu một cách hiệu quả và không chặn luồng chính của ứng dụng.
# create_async_engine là một hàm được sử dụng để tạo ra một engine kết nối đến cơ sở dữ liệu một cách bất đồng bộ.
# async_sessionmaker là một hàm được sử dụng để tạo ra một sessionmaker, giúp quản lý các phiên làm việc với cơ sở dữ liệu một cách hiệu quả và không chặn luồng chính của ứng dụng.
from sqlalchemy.orm import DeclarativeBase, relationship
# DeclarativeBase là một lớp cơ sở trong SQLAlchemy được sử dụng để định nghĩa các mô hình dữ liệu (models) trong cơ sở dữ liệu.
# DeclarativeBase: lớp cha của tất cả model.
# relationship(): tạo quan hệ giữa các bảng.
from fastapi_users.db import SQLAlchemyUserDatabase, SQLAlchemyBaseUserTableUUID
# SQLAlchemyUserDatabase: lớp cơ sở để quản lý người dùng trong cơ sở dữ liệu sử dụng SQLAlchemy.
# SQLAlchemyBaseUserTableUUID: lớp cơ sở để định nghĩa bảng người dùng với UUID làm khóa chính trong cơ sở dữ liệu sử dụng SQLAlchemy.
from fastapi import Depends
# Depends được sử dụng để khai báo các phụ thuộc (dependencies) trong FastAPI, cho phép bạn dễ dàng quản lý và sử dụng các thành phần khác nhau trong ứng dụng của mình một cách hiệu quả và linh hoạt.

DATABASE_URL = "sqlite+aiosqlite:///./test.db"

class Base(DeclarativeBase):
    pass

class User(SQLAlchemyBaseUserTableUUID, Base):
    relationship("Post", back_populates="user") # Thiết lập quan hệ giữa bảng User và bảng Post, cho phép truy cập các bài đăng của người dùng thông qua thuộc tính "owner"
    #posts = relationship("Post", back_populates="user") # Thiết lập quan hệ giữa bảng User và bảng Post, cho phép truy cập thông tin người dùng của bài đăng thông qua thuộc tính "user"

class Post(Base):
    __tablename__ = "posts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False) # Khóa ngoại liên kết đến bảng User, đảm bảo rằng mỗi bài đăng phải thuộc về một người dùng cụ thể
    caption = Column(Text)
    url = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="posts") # Thiết lập quan hệ giữa bảng Post và bảng User, cho phép truy cập thông tin người dùng của bài đăng thông qua thuộc tính "user"

engine = create_async_engine(DATABASE_URL) # Tạo engine kết nối đến cơ sở dữ liệu
async_session = async_sessionmaker(engine, expire_on_commit=False) # Tạo sessionmaker để quản lý các phiên làm việc với cơ sở dữ liệu

async def create_db_and_tables(): # Tạo cơ sở dữ liệu và bảng nếu chúng chưa tồn tại
    async with engine.begin() as conn: # Mở một kết nối bất đồng bộ đến cơ sở dữ liệu
        await conn.run_sync(Base.metadata.create_all) # Chạy đồng bộ để tạo bảng dựa trên metadata của model Post

async def get_async_session() -> AsyncGenerator[AsyncSession, None]: # Hàm này trả về một generator bất đồng bộ để cung cấp một phiên làm việc với cơ sở dữ liệu
    async with async_session() as session: # Mở một phiên làm việc bất đồng bộ với cơ sở dữ liệu
        yield session # Trả về phiên làm việc để sử dụng trong các phần khác của ứng dụng, sau khi sử dụng xong sẽ tự động đóng phiên làm việc.

async def get_user_db(session: AsyncSession = Depends(get_async_session)): # Hàm này trả về một instance của SQLAlchemyUserDatabase để quản lý người dùng trong cơ sở dữ liệu
    yield SQLAlchemyUserDatabase(session, User) # Trả về một instance của SQLAlchemyUserDatabase, sử dụng phiên làm việc bất đồng bộ và model User để quản lý người dùng trong cơ sở dữ liệu.