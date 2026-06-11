from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from app import user
from app.schemas import PostCreate, PostResponse, UserRead, UserCreate, UserUpdate
from app.db import Post, create_db_and_tables, get_async_session, User
from sqlalchemy.ext.asyncio import AsyncSession
# Import AsyncSession để sử dụng trong các hàm xử lý dữ liệu bất đồng bộ với cơ sở dữ liệu.
from contextlib import asynccontextmanager
# Import asynccontextmanager để tạo một context manager bất đồng bộ, giúp quản lý các phiên làm việc với cơ sở dữ liệu một cách hiệu quả và không chặn luồng chính của ứng dụng.
from sqlalchemy import select 
# Import select để thực hiện các truy vấn chọn dữ liệu từ cơ sở dữ liệu một cách hiệu quả và linh hoạt.
from app.images import imagekit
import shutil, os, uuid, tempfile
from app.user import auth_backend, fastapi_users, current_active_user
# Import auth_backend, fastapi_users và current_active_user để quản lý xác thực người dùng

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables() # Tạo cơ sở dữ liệu và bảng nếu chúng chưa tồn tại khi ứng dụng khởi động
    yield # Cho phép ứng dụng tiếp tục chạy sau khi đã hoàn thành việc tạo cơ sở dữ liệu và bảng

app = FastAPI(lifespan=lifespan) # Khởi tạo ứng dụng FastAPI và sử dụng lifespan để quản lý vòng đời của ứng dụng
app.include_router(fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"]) # Thêm router cho các endpoint liên quan đến xác thực người dùng (đăng nhập, đăng xuất, v.v.)
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"]) # Thêm router cho các endpoint liên quan đến đăng ký người dùng
app.include_router(fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"]) # Thêm router cho các endpoint liên quan đến đặt lại mật khẩu
app.include_router(fastapi_users.get_verify_router(UserRead), prefix="/auth", tags=["auth"]) # Thêm router cho các endpoint liên quan đến xác minh tài khoản người dùng
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate), prefix="/users", tags=["users"]) # Thêm router cho các endpoint liên quan đến quản lý người dùng (xem thông tin, cập nhật thông tin, v.v.)

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    temp_file_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name
            shutil.copyfileobj(file.file, temp_file)

        with open(temp_file_path, "rb") as f:
            upload_result = imagekit.files.upload(
                file=f,
                file_name=file.filename,
                use_unique_file_name=True,
                tags=["backend-upload"]
            )

        if upload_result.response_metadata.status_code == 200:
            post = Post(
                user_id=user.id,
                caption=caption,
                url=upload_result.url,
                file_type="video" if file.content_type.startswith("video/") else "image",
                file_name=upload_result.name,
            )

            session.add(post)
            await session.commit()
            await session.refresh(post)

            return post

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        file.file.close()

@app.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    # Thực hiện truy vấn chọn tất cả các bài đăng từ cơ sở dữ liệu, sắp xếp theo thời gian tạo giảm dần
    posts = [row[0] for row in result.all()] # Lấy tất cả các bài đăng từ kết quả truy vấn

    result = await session.execute(select(User))
    users = [row[0] for row in result.all()] # Lấy tất cả người dùng từ cơ sở dữ liệu
    user_dict = {user.id: user for user in users} # Tạo một từ điển ánh xạ giữa ID người dùng và đối tượng người dùng để dễ dàng truy cập thông tin người dùng khi xử lý các bài đăng

    posts_data = []
    for post in posts:
        posts_data.append(
            {
                "id": str(post.id),
                "user_id": str(post.user_id),
                "caption": post.caption,
                "url": post.url,
                "file_type": post.file_type,
                "file_name": post.file_name,
                "created_at": post.created_at.isoformat(),
                "is_owner": post.user_id == user.id,
                "email": user_dict.get(post.user_id, "Unknown"),
            }
        )

    return {"posts": posts_data} # Trả về danh sách các bài đăng dưới dạng JSON

@app.delete("/posts/{post_id}")
async def delete_post(post_id: str, session: AsyncSession = Depends(get_async_session)):
    try:
        post_id = uuid.UUID(post_id) # Chuyển đổi post_id từ chuỗi sang UUID
        
        result = await session.execute(select(Post).where(Post.id == post_id))
        post = result.scalars().first() # Tìm bài đăng theo ID

        if not post:
            raise HTTPException(status_code=404, detail="Post not found") # Nếu không tìm thấy bài đăng, trả về lỗi 404

        if post.user_id != user.id:
            raise HTTPException(status_code=403, detail="Not authorized to delete this post") # Nếu người dùng không phải là chủ sở hữu của bài đăng, trả về lỗi 403
        
        await session.delete(post) # Xóa bài đăng khỏi cơ sở dữ liệu
        await session.commit() # Lưu thay đổi vào cơ sở dữ liệu

        return {"success": True, "message": "Post deleted successfully"} # Trả về thông báo thành công sau khi xóa bài đăng
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Nếu có lỗi xảy ra, trả về lỗi 500 với chi tiết lỗi    