from .base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    def open(self):
        super().open(self.PATH)

    def fill_phone(self, phone):
        self.page.get_by_placeholder("请输入手机号").fill(phone)

    def fill_code(self, code):
        self.page.get_by_placeholder("请输入验证码").fill(code)

    def fill_password(self, password):
        self.page.get_by_placeholder("请输入密码").fill(password)

    def submit(self):
        self.page.get_by_role("button", name="登录").first.click()

    def login(self, phone, password, code):
        self.fill_phone(phone)
        self.fill_password(password)
        self.fill_code(code)
        self.submit()
