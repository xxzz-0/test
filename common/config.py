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


@dataclass(frozen=True)
class Settings:
    base_url: str = (os.getenv("BASE_URL") or "http://127.0.0.1:5173").rstrip("/")
    api_url: str = (os.getenv("API_URL") or "http://127.0.0.1:8080").rstrip("/")
    test_phone: str = os.getenv("TEST_PHONE", "").strip()
    test_password: str = os.getenv("TEST_PASSWORD", "").strip()
    test_nickname: str = os.getenv("TEST_NICKNAME", "自动化测试").strip()
    test_login_code: str = os.getenv("TEST_LOGIN_CODE", "123456").strip()
    headless: bool = _as_bool(os.getenv("HEADLESS"), True)
    verify_ssl: bool = _as_bool(os.getenv("VERIFY_SSL"), True)
    api_timeout: int = int(os.getenv("API_TIMEOUT", "10"))
    ui_timeout: int = int(os.getenv("UI_TIMEOUT", "10000"))

    redis_host: str = os.getenv("REDIS_HOST", "127.0.0.1")
    redis_port: int = int(os.getenv("REDIS_PORT", "6379"))
    redis_password: str = os.getenv("REDIS_PASS", "")
    redis_db: int = int(os.getenv("REDIS_DB", "0"))
    cache_key_prefix: str = os.getenv("CACHE_KEY_PREFIX", "blog:cache:")
    user_cache_prefix: str = os.getenv("USER_CACHE_PREFIX", "user:")
    # Django 默认 key 规则：{KEY_PREFIX}:{VERSION}:{KEY}
    cache_version: str = os.getenv("CACHE_VERSION", "1")

    # 指定 chromium 可执行文件；留空则用 playwright 自带版本
    browser_executable: str = os.getenv("BROWSER_EXECUTABLE", "").strip()

    @property
    def has_credentials(self):
        return bool(self.test_phone and self.test_password)


settings = Settings()
