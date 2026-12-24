import pytest

from api.clients.base import ApiClient
from common.assertions import assert_api_error, assert_api_success
from common.config import settings
from common.redis_helper import clear_login_locks


@pytest.mark.api
def test_authenticated_session(auth_client):
    """auth_client fixture 已完成登录，这里验证 Cookie 登录态可用。"""
    response = auth_client.me()
    body = assert_api_success(response)

    assert body.get("data") or body.get("phone") or body.get("id"), body


@pytest.mark.api
def test_login_wrong_password(api_client):
    if not settings.test_phone:
        pytest.skip("缺少 TEST_PHONE 配置")

    clear_login_locks(settings.test_phone)
    response = api_client.login(
        settings.test_phone,
        "definitely-wrong-password",
        settings.test_login_code,
    )
    assert_api_error(response, expected_status=(400, 401, 403))


@pytest.mark.api
def test_unauthenticated_cannot_create_article(api_reachable):
    client = ApiClient(
        settings.api_url,
        settings.api_timeout,
        verify_ssl=settings.verify_ssl,
    )
    try:
        response = client.post(
            "/api/articles/",
            json={
                "title": "未登录创建文章",
                "content": "<p>should fail</p>",
                "category": 1,
            },
        )
        assert response.status_code in (401, 403), response.text
    finally:
        client.close()
