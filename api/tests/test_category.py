import pytest

from common.assertions import assert_api_error, assert_api_success
from common.data_factory import unique_title


@pytest.mark.api
def test_category_list(article_client):
    body = assert_api_success(article_client.list_categories())

    assert "results" in body["data"]
    assert body["data"]["count"] >= 0


@pytest.mark.api
def test_category_crud(article_client):
    """创建 → 重名拦截 → 改名 → 删除（软删除）。"""
    name = unique_title("自动化分类")
    created = assert_api_success(article_client.create_category(name, sort=99))
    category_id = created["data"]["id"]

    try:
        assert created["data"]["name"] == name

        duplicate = article_client.create_category(name)
        assert_api_error(duplicate, expected_status=(400,))

        new_name = f"{name}-改"
        updated = assert_api_success(
            article_client.update_category(category_id, name=new_name)
        )
        assert updated["data"]["name"] == new_name
    finally:
        deleted = assert_api_success(article_client.delete_category(category_id))
        assert deleted["data"]["category_id"] == category_id


@pytest.mark.api
def test_category_delete_then_absent(article_client):
    name = unique_title("自动化分类待删")
    created = assert_api_success(article_client.create_category(name))
    category_id = created["data"]["id"]

    assert_api_success(article_client.delete_category(category_id))

    body = assert_api_success(article_client.list_categories(page_size=100))
    assert category_id not in [item["id"] for item in body["data"]["results"]]
