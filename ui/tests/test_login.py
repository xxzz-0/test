import re

import pytest
from playwright.sync_api import expect

from common.config import settings
from common.redis_helper import clear_login_locks, clear_throttles, seed_login_code
from ui.pages.home_page import HomePage
from ui.pages.login_page import LoginPage


@pytest.mark.ui
def test_login_page_visible(page):
    login_page = LoginPage(page, settings.base_url)
    login_page.open()

    expect(page.get_by_text("用户登录")).to_be_visible(timeout=settings.ui_timeout)
    expect(page.get_by_placeholder("请输入手机号")).to_be_visible(
        timeout=settings.ui_timeout
    )


@pytest.mark.ui
def test_home_page_visible(page):
    home_page = HomePage(page, settings.base_url)
    home_page.open()

    expect(page.locator("body")).to_be_visible(timeout=settings.ui_timeout)


@pytest.mark.ui
@pytest.mark.smoke
def test_login_success(browser):
    """完整登录链路：手机号 + 密码 + 验证码 → 跳转首页 + Cookie 生效。

    验证码由 Redis 预置（后端登录强制校验 code），并用独立 context
    避免把登录态泄漏给其他 UI 用例。
    """
    if not settings.has_credentials:
        pytest.skip("缺少 TEST_PHONE / TEST_PASSWORD，请在 .env.test 中配置")

    clear_throttles()
    clear_login_locks(settings.test_phone)
    seed_login_code(settings.test_phone, settings.test_login_code)

    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        ignore_https_errors=not settings.verify_ssl,
    )
    page = context.new_page()
    try:
        login_page = LoginPage(page, settings.base_url)
        login_page.open()
        login_page.login(
            settings.test_phone,
            settings.test_password,
            settings.test_login_code,
        )

        # 登录成功后前端会 500ms 后跳转首页
        page.wait_for_url(lambda url: "/login" not in url, timeout=settings.ui_timeout)

        # Cookie 已写入：用同一个浏览器上下文调用后端登录态接口
        response = context.request.get(
            f"{settings.api_url}/api/check-login/",
            ignore_https_errors=True,
        )
        assert response.ok, response.text
        assert response.json()["is_login"] is True, response.json()
    finally:
        context.close()


@pytest.mark.ui
def test_login_wrong_code_stays_on_login(page):
    """验证码错误时停留登录页，不会误跳转。"""
    if not settings.has_credentials:
        pytest.skip("缺少 TEST_PHONE / TEST_PASSWORD，请在 .env.test 中配置")

    clear_throttles()
    clear_login_locks(settings.test_phone)
    seed_login_code(settings.test_phone, settings.test_login_code)

    login_page = LoginPage(page, settings.base_url)
    login_page.open()
    login_page.login(settings.test_phone, settings.test_password, "000000")

    expect(page).to_have_url(re.compile(r"/login"), timeout=settings.ui_timeout)
