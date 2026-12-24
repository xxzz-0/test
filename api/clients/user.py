from .auth import AuthClient


class UserClient(AuthClient):
    """用户模块：注册、资料、改密、登出、账号管理。"""

    def check_login(self):
        return self.get("/api/check-login/")

    def register(
        self,
        phone: str,
        password: str,
        password_confirm: str = None,
        nickname: str = "自动化测试用户",
        gender: int = 2,
        **extra,
    ):
        payload = {
            "phone": phone,
            "password": password,
            "password_confirm": password_confirm or password,
            "nickname": nickname,
            "gender": gender,
        }
        payload.update(extra)
        return self.post("/api/user/users/register/", json=payload)

    def update_profile(self, **payload):
        return self.patch("/api/user/users/update_profile/", json=payload)

    def change_password(self, old_password: str, new_password: str, confirm_password: str = None):
        return self.patch(
            "/api/user/users/change_password/",
            json={
                "old_password": old_password,
                "new_password": new_password,
                "confirm_password": confirm_password or new_password,
            },
        )

    def logout(self):
        return self.post("/api/user/users/logout/")

    def deactivate_account(self):
        return self.post("/api/user/users/deactivate_account/")

    def remove_user(self, user_id: int):
        return self.delete(f"/api/user/users/{user_id}/")

    def upload_avatar(self, file_tuple):
        return self.post("/api/user/users/upload_avatar/", files={"file": file_tuple})
