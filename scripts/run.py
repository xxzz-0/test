"""一键运行入口：环境自检 → 执行 pytest → 输出报告。

用法::

    python scripts/run.py api          # 只跑 API（默认，跳过 integration）
    python scripts/run.py ui           # 只跑 UI
    python scripts/run.py smoke        # 冒烟集
    python scripts/run.py integration  # 需要 RAG/Ollama/Qdrant
    python scripts/run.py all          # 全量
    python scripts/run.py api -x -k article   # 其余参数透传给 pytest
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import redis
import requests
import urllib3

from common.config import settings

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TARGETS = {
    "api": ["api/tests", "-m", "not integration"],
    "ui": ["ui/tests"],
    "smoke": ["-m", "smoke"],
    "integration": ["api/tests", "-m", "integration"],
    "all": [],
}


def check_api():
    url = f"{settings.api_url}/api/check-login/"
    try:
        response = requests.get(url, timeout=5, verify=settings.verify_ssl)
    except requests.RequestException as exc:
        return False, f"API 不可达 {url} ({exc})"
    return True, f"API {url} -> HTTP {response.status_code}"


def check_redis():
    try:
        client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_password or None,
            db=settings.redis_db,
            socket_connect_timeout=3,
        )
        client.ping()
        client.close()
    except Exception as exc:
        return False, f"Redis 不可达 {settings.redis_host}:{settings.redis_port} ({exc})"
    return True, f"Redis {settings.redis_host}:{settings.redis_port} -> PONG"


def check_account():
    if not settings.has_credentials:
        return False, "缺少 TEST_PHONE / TEST_PASSWORD，请在 .env.test 中配置"
    phone = settings.test_phone
    return True, f"测试账号 {phone[:3]}****{phone[-4:]}"


def check_browser():
    if settings.browser_executable:
        return True, f"Chromium {settings.browser_executable}"

    root = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
    for directory in sorted(root.glob("chromium-*"), reverse=True):
        for sub in ("chrome-win", "chrome-win64"):
            exe = directory / sub / "chrome.exe"
            if exe.exists():
                return True, f"Chromium {exe}"
    return False, "未找到 chromium，请执行 playwright install chromium 或配置 BROWSER_EXECUTABLE"


def main():
    parser = argparse.ArgumentParser(description="博客系统自动化测试一键运行")
    parser.add_argument("target", nargs="?", default="api", choices=sorted(TARGETS))
    parser.add_argument("extra", nargs=argparse.REMAINDER, help="透传给 pytest 的额外参数")
    args = parser.parse_args()

    checks = [check_api(), check_redis(), check_account()]
    if args.target in ("ui", "all"):
        checks.append(check_browser())

    print("=== 环境自检 ===")
    healthy = True
    for passed, message in checks:
        print(f"[{'OK  ' if passed else 'FAIL'}] {message}")
        healthy = healthy and passed

    if not healthy:
        print("\n环境自检未通过，已终止。请先修复上面标记为 FAIL 的项。")
        return 2

    command = [sys.executable, "-m", "pytest", *TARGETS[args.target], *args.extra]
    print("\n=== 执行 ===")
    print(" ".join(command))

    result = subprocess.run(command, cwd=ROOT)

    report = ROOT / "reports" / "report.html"
    if report.exists():
        print(f"\n报告: {report}")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
