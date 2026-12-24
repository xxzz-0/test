import pytest
import requests

pytest_plugins = ["common.report_plugin"]

from api.clients.article import ArticleClient
from api.clients.comment import CommentClient
from api.clients.notification import NotificationClient
from api.clients.rag import RagClient
from api.clients.system import SystemClient
from api.clients.user import UserClient
from common.assertions import assert_api_success
from common.config import settings
from common.data_factory import article_payload, unique_phone
from common.redis_helper import clear_login_locks, clear_throttles, seed_login_code

if not settings.verify_ssl:
    import urllib3

    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


@pytest.fixture(scope="session")
def api_reachable():
    """API 不可达或网关异常时跳过用例，避免把环境问题误报成用例失败。"""
    probe_url = f"{settings.api_url}/api/check-login/"
    try:
        response = requests.get(
            probe_url,
            timeout=3,
            verify=settings.verify_ssl,
        )
    except requests.RequestException as exc:
        pytest.skip(f"API 不可达: {probe_url} ({exc})")

    if response.status_code >= 500:
        pytest.skip(
            f"API 网关/后端异常: HTTP {response.status_code} ({probe_url})"
        )


@pytest.fixture(autouse=True)
def reset_throttles(api_reachable):
    """后端限流（登录 5/分钟、发文 5/小时）会误伤自动化测试，每个用例前清空计数。"""
    clear_throttles()


@pytest.fixture(scope="session")
def api_client(api_reachable):
    """未登录的 API 客户端。"""
    client = UserClient(
        settings.api_url,
        settings.api_timeout,
        verify_ssl=settings.verify_ssl,
    )
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth_client(api_reachable):
    """已登录的 API 客户端；未配置测试账号时跳过。"""
    if not settings.has_credentials:
        pytest.skip("缺少 TEST_PHONE / TEST_PASSWORD，请在 .env.test 中配置")

    client = UserClient(
        settings.api_url,
        settings.api_timeout,
        verify_ssl=settings.verify_ssl,
    )

    try:
        clear_login_locks(settings.test_phone)
        seed_login_code(settings.test_phone, settings.test_login_code)
    except Exception as exc:
        client.close()
        pytest.fail(
            "无法写入 Redis 登录验证码，请检查 REDIS_HOST / REDIS_PORT / REDIS_DB："
            f"{exc}"
        )

    response = client.login(
        settings.test_phone,
        settings.test_password,
        settings.test_login_code,
    )
    if response.status_code == 401:
        pytest.fail(
            "测试账号登录失败，请检查 .env.test 的 TEST_PHONE / TEST_PASSWORD："
            f"{response.json().get('msg')}"
        )
    assert_api_success(response)
    yield client
    client.close()


@pytest.fixture
def article_client(auth_client):
    return ArticleClient(
        settings.api_url,
        settings.api_timeout,
        session=auth_client.session,
        verify_ssl=settings.verify_ssl,
    )


@pytest.fixture
def comment_client(auth_client):
    return CommentClient(
        settings.api_url,
        settings.api_timeout,
        session=auth_client.session,
        verify_ssl=settings.verify_ssl,
    )


@pytest.fixture
def notification_client(auth_client):
    return NotificationClient(
        settings.api_url,
        settings.api_timeout,
        session=auth_client.session,
        verify_ssl=settings.verify_ssl,
    )


@pytest.fixture
def rag_client(auth_client):
    return RagClient(
        settings.api_url,
        settings.api_timeout,
        session=auth_client.session,
        verify_ssl=settings.verify_ssl,
    )


@pytest.fixture
def system_client(auth_client):
    return SystemClient(
        settings.api_url,
        settings.api_timeout,
        session=auth_client.session,
        verify_ssl=settings.verify_ssl,
    )


@pytest.fixture
def temp_user_client(api_client, auth_client):
    """注册一个临时用户并登录，用例结束后由管理员账号删除该用户。

    用于验证注册/改资料/改密/登出这些会改变自身登录态的接口，
    避免污染共享的 auth_client。
    """
    phone = unique_phone()
    password = "Temp@123456"

    register_response = api_client.register(phone, password)
    body = register_response.json()
    if register_response.status_code >= 400:
        pytest.skip(f"临时用户注册失败：{body.get('msg') or body}")

    user_id = body["data"]["id"]
    client = UserClient(
        settings.api_url,
        settings.api_timeout,
        verify_ssl=settings.verify_ssl,
    )
    try:
        clear_throttles()
        clear_login_locks(phone)
        seed_login_code(phone, settings.test_login_code)
        assert_api_success(client.login(phone, password, settings.test_login_code))

        client.phone = phone
        client.password = password
        client.user_id = user_id
        yield client
    finally:
        client.close()
        try:
            auth_client.remove_user(user_id)
        except Exception:
            pass


@pytest.fixture(scope="session")
def category_id(auth_client):
    """取一个已有分类用于创建文章；没有分类时跳过。"""
    response = auth_client.get("/api/categories/")
    body = assert_api_success(response)
    data = body.get("data")

    if isinstance(data, dict):
        items = data.get("results") or data.get("list") or []
    else:
        items = data or []

    if not items:
        pytest.skip("系统里没有可用分类，请先在后台创建一个分类")

    return items[0]["id"]


@pytest.fixture
def created_article(article_client, category_id):
    """创建一篇文章，测试结束后自动删除。"""
    payload = article_payload(category_id)
    response = article_client.create(**payload)
    assert_api_success(response)
    article_id = article_client.find_id_by_title(payload["title"])

    yield article_id

    try:
        article_client.remove(article_id)
    except Exception:
        pass


@pytest.fixture
def draft_article(article_client, category_id):
    """创建一篇草稿，草稿不在公开列表里，只能按 status=draft 查到。"""
    payload = article_payload(category_id, status="draft")
    assert_api_success(article_client.create(**payload))
    article_id = article_client.find_id_by_title(payload["title"], status="draft")

    yield article_id

    try:
        article_client.remove(article_id)
    except Exception:
        pass
