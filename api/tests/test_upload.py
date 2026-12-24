import pytest

from common.assertions import assert_api_error, assert_api_success
from common.data_factory import image_file


@pytest.mark.api
def test_upload_cover(article_client, system_client):
    """上传封面：返回 /media/ 地址与 image_id，且出现在图片库里。"""
    response = article_client.upload_cover(image_file("autotest-cover"))
    body = assert_api_success(response)
    data = body["data"]

    assert data["url"].startswith("/media/")
    image_id = data["image_id"]

    try:
        listed = assert_api_success(system_client.images())
        assert image_id in [item["id"] for item in listed["data"]]
    finally:
        assert_api_success(system_client.delete_image(image_id))


@pytest.mark.api
def test_upload_cover_rejects_non_image(article_client):
    response = article_client.upload_cover(("autotest.txt", b"not an image", "text/plain"))

    assert_api_error(response, expected_status=(400,))


@pytest.mark.api
def test_upload_avatar(temp_user_client, system_client):
    """头像上传：成功后清理图片库记录，避免脏数据。"""
    name, content, mime = image_file("autotest-avatar")

    response = temp_user_client.upload_avatar((name, content, mime))
    body = assert_api_success(response)
    assert body.get("data"), body

    images = assert_api_success(system_client.images()).get("data") or []
    image_ids = [item["id"] for item in images if item.get("name") == name]
    if image_ids:
        assert_api_success(system_client.batch_delete_images(image_ids))
