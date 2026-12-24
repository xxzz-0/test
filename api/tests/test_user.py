import pytest

from common.assertions import assert_api_error, assert_api_success
from common.data_factory import unique_phone


@pytest.mark.api
@pytest.mark.smoke
def test_check_login_anonymous(api_client):
    body = assert_api_success(api_client.check_login())
    assert body["is_login"] is False
    assert body["user"] is None


@pytest.mark.api
def test_check_login_authenticated(auth_client):
    body = assert_api_success(auth_client.check_login())
    assert body["is_login"] is True


@pytest.mark.api
def test_me_masks_phone(auth_client):
    body = assert_api_success(auth_client.me())
    data = body["data"]

    assert data["id"]
    assert "****" in data["phone"], f"手机号未脱敏: {data['phone']}"


@pytest.mark.api
def test_register_success_and_duplicate_rejected(auth_client, api_client):
    phone = unique_phone()
    password = "Regress@123456"

    response = api_client.register(phone, password)
    body = assert_api_success(response)
    assert body["code"] == 201
    user_id = body["data"]["id"]

    try:
        duplicate = api_client.register(phone, password)
        assert_api_error(duplicate, expected_status=(400,))
    finally:
        auth_client.remove_user(user_id)


@pytest.mark.api
def test_register_password_mismatch_rejected(api_client):
    response = api_client.register(
        unique_phone(),
        "Regress@123456",
        password_confirm="Other@123456",
    )

    assert_api_error(response, expected_status=(400,))


@pytest.mark.api
def test_update_profile_nickname(temp_user_client):
    new_nickname = "自动化改名"

    body = assert_api_success(temp_user_client.update_profile(nickname=new_nickname))
    assert body["data"]["nickname"] == new_nickname


@pytest.mark.api
def test_change_password_wrong_old_password(temp_user_client):
    response = temp_user_client.change_password("wrong-password", "Newpass@123456")

    assert_api_error(response, expected_status=(400,))


@pytest.mark.api
def test_logout_invalidates_session(temp_user_client):
    assert_api_success(temp_user_client.logout())

    response = temp_user_client.me()
    assert response.status_code == 401, response.text
