import os
import re
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from common.config import settings

ARTIFACT_DIR = Path("reports") / "artifacts"


def _chromium_executable():
    """playwright 自带的浏览器缺失时，复用本机 ms-playwright 缓存里的 chromium。"""
    if settings.browser_executable:
        return settings.browser_executable

    root = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
    for directory in sorted(root.glob("chromium-*"), reverse=True):
        for sub in ("chrome-win", "chrome-win64"):
            exe = directory / sub / "chrome.exe"
            if exe.exists():
                return str(exe)
    return None


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)


@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance):
    browser = playwright_instance.chromium.launch(
        headless=settings.headless,
        executable_path=_chromium_executable(),
    )
    yield browser
    browser.close()


@pytest.fixture(scope="session")
def browser_context(browser):
    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        ignore_https_errors=not settings.verify_ssl,
    )
    yield context
    context.close()


@pytest.fixture
def page(browser_context, request):
    page = browser_context.new_page()
    yield page

    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        shot = ARTIFACT_DIR / (re.sub(r"[^\w.-]+", "_", request.node.nodeid) + ".png")
        try:
            page.screenshot(path=str(shot), full_page=True)
        except Exception:
            pass

    page.close()
