import pytest

from api.clients.system import SystemClient
from common.assertions import assert_api_success
from common.config import settings


def _system_client(api_client):
    """复用未登录 session 的系统客户端。"""
    return SystemClient(
        settings.api_url,
        settings.api_timeout,
        session=api_client.session,
        verify_ssl=settings.verify_ssl,
    )


@pytest.mark.api
def test_public_site_settings(api_client):
    """站点基础信息是公开接口，未登录也能拿到。"""
    body = assert_api_success(_system_client(api_client).settings())
    data = body["data"]

    assert data.get("site_name")
    assert "site_description" in data


@pytest.mark.api
def test_dashboard_stats_requires_admin(api_client):
    response = _system_client(api_client).dashboard_stats()

    assert response.status_code in (401, 403), response.text


@pytest.mark.api
def test_dashboard_stats_fields(system_client):
    body = assert_api_success(system_client.dashboard_stats())
    data = body["data"]

    for key in ("total_users", "total_articles", "total_comments"):
        assert key in data, f"缺少统计字段 {key}: {data}"


@pytest.mark.api
def test_image_list(system_client):
    body = assert_api_success(system_client.images())

    assert isinstance(body["data"], list)
