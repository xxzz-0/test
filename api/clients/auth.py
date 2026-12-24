from .base import ApiClient


class AuthClient(ApiClient):
    """登录、当前用户等认证相关接口。"""

    def login(self, phone: str, password: str, code: str):
        return self.post(
            "/api/login/",
            json={"phone": phone, "password": password, "code": code},
        )

    def me(self):
        return self.get("/api/user/users/me/")
