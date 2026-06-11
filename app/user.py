import uuid
from typing import Optional
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, UUIDIDMixin, FastAPIUsers, models
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users.db import SQLAlchemyUserDatabase
from app.db import User, get_user_db

SECRET = "NGOHUNG810HAHA" # Thay thế bằng một chuỗi bí mật mạnh mẽ và an toàn trong môi trường sản xuất

class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

    async def on_after_register(self, user: User, request: Optional[Request] = None):
        print(f"User {user.id} has registered.")
    # Hàm này được gọi sau khi một người dùng mới đăng ký thành công. Nó nhận đối tượng user và request (nếu có) làm tham số và in ra một thông báo cho biết người dùng đã đăng ký.
    
    async def on_after_forgot_password(self, user: User, token: str, request: Optional[Request] = None):
        print(f"User {user.id} has forgot their password. Reset token: {token}")
    # Hàm này được gọi sau khi một người dùng yêu cầu đặt lại mật khẩu. Nó nhận đối tượng user, token đặt lại mật khẩu và request (nếu có) làm tham số và in ra một thông báo cho biết người dùng đã quên mật khẩu cùng với token đặt lại.

    async def on_after_request_verify(self, user: User, token: str, request: Optional[Request] = None):
        print(f"User {user.id} has requested verification. Verification token: {token}")
    # Hàm này được gọi sau khi một người dùng yêu cầu xác minh tài khoản. Nó nhận đối tượng user, token xác minh và request (nếu có) làm tham số và in ra một thông báo cho biết người dùng đã yêu cầu xác minh.

async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)

bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")
# BearerTransport được sử dụng để định nghĩa phương thức xác thực bằng token trong FastAPI Users, cho phép người dùng đăng nhập và nhận token JWT để xác thực các yêu cầu tiếp theo.

def get_jwt_strategy():
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)
# JWTStrategy được sử dụng để định nghĩa chiến lược xác thực bằng JWT trong FastAPI Users, cho phép tạo và xác thực các token JWT với một chuỗi bí mật và thời gian sống cụ thể.

auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)
# AuthenticationBackend được sử dụng để định nghĩa một backend xác thực trong FastAPI Users, kết hợp giữa phương thức xác thực (transport) và chiến lược xác thực (get_strategy) để quản lý quá trình xác thực người dùng.

fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)
# FastAPIUsers là một lớp trong FastAPI Users được sử dụng để quản lý người dùng và xác thực trong ứng dụng FastAPI, cho phép dễ dàng tích hợp các tính năng liên quan đến người dùng như đăng ký, đăng nhập, xác thực, v.v. với sự hỗ trợ của các backend xác thực đã định nghĩa.
current_active_user = fastapi_users.current_user(active=True)
# current_active_user là một dependency trong FastAPI Users được sử dụng để lấy thông tin người dùng hiện tại đang hoạt động (active) trong ứng dụng FastAPI, cho phép kiểm tra trạng thái hoạt động của người dùng và truy cập thông tin của họ trong các endpoint yêu cầu xác thực.