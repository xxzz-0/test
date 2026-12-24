import pytest

from api.clients.notification import NotificationClient
from common.assertions import assert_api_success
from common.config import settings


@pytest.mark.api
def test_notification_list_shape(notification_client):
    body = assert_api_success(notification_client.list_notifications())
    data = body["data"]

    assert "count" in data
    assert isinstance(data["results"], list)


@pytest.mark.api
def test_unread_count_and_mark_all_read(notification_client):
    before = assert_api_success(notification_client.unread_count())["data"]["unread_count"]
    assert before >= 0

    assert_api_success(notification_client.mark_all_read())

    after = assert_api_success(notification_client.unread_count())["data"]["unread_count"]
    assert after == 0


@pytest.mark.api
def test_mark_read_missing_notification(notification_client):
    response = notification_client.mark_read(99999999)

    assert response.status_code == 404, response.text


@pytest.mark.api
def test_notification_requires_login(api_client):
    client = NotificationClient(
        settings.api_url,
        settings.api_timeout,
        session=api_client.session,
        verify_ssl=settings.verify_ssl,
    )
    response = client.list_notifications()

    assert response.status_code in (401, 403), response.text
