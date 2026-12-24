from .base_page import BasePage


class HomePage(BasePage):
    PATH = "/"

    def open(self):
        super().open(self.PATH)
