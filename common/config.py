import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env.test")
load_dotenv(ROOT_DIR / ".env")


def _as_bool(value, default=False):
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _as_int(value, default):
    """容忍空字符串。

    CI 里未配置的 secret 会被注入成空串（不是不存在），
    直接 int("") 会抛 ValueError 导致 conftest 导入失败。
    """
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def _as_str(value, default):
    """空串同样回退到默认值，避免 ``os.getenv(k, d)`` 拿到空串。"""
    text = (value or "").strip()
    return text or default


@dataclass(frozen=True)
class Settings:
    base_url: str = (os.getenv("BASE_URL") or "http://127.0.0.1:5173").rstrip("/")
    api_url: str = (os.getenv("API_URL") or "http://127.0.0.1:8080").rstrip("/")
    test_phone: str = os.getenv("TEST_PHONE", "").strip()
    test_password: str = os.getenv("TEST_PASSWORD", "").strip()
    test_nickname: str = _as_str(os.getenv("TEST_NICKNAME"), "自动化测试")
    test_login_code: str = _as_str(os.getenv("TEST_LOGIN_CODE"), "123456")
    headless: bool = _as_bool(os.getenv("HEADLESS"), True)
    verify_ssl: bool = _as_bool(os.getenv("VERIFY_SSL"), True)
    api_timeout: int = _as_int(os.getenv("API_TIMEOUT"), 10)
    ui_timeout: int = _as_int(os.getenv("UI_TIMEOUT"), 10000)

    redis_host: str = _as_str(os.getenv("REDIS_HOST"), "127.0.0.1")
    redis_port: int = _as_int(os.getenv("REDIS_PORT"), 6379)
    redis_password: str = os.getenv("REDIS_PASS", "")
    redis_db: int = _as_int(os.getenv("REDIS_DB"), 0)
    cache_key_prefix: str = _as_str(os.getenv("CACHE_KEY_PREFIX"), "blog:cache:")
    user_cache_prefix: str = _as_str(os.getenv("USER_CACHE_PREFIX"), "user:")
    # Django 默认 key 规则：{KEY_PREFIX}:{VERSION}:{KEY}
    cache_version: str = _as_str(os.getenv("CACHE_VERSION"), "1")

    # 指定 chromium 可执行文件；留空则用 playwright 自带版本
    browser_executable: str = os.getenv("BROWSER_EXECUTABLE", "").strip()

    @property
    def has_credentials(self):
        return bool(self.test_phone and self.test_password)


settings = Settings()
