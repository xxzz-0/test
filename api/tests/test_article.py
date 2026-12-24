import pytest

from api.clients.base import ApiClient
from common.assertions import assert_api_error, assert_api_success
from common.config import settings
from common.data_factory import article_payload, unique_title


@pytest.mark.api
def test_create_and_get_article(article_client, category_id):
    payload = article_payload(category_id, title=unique_title())
    create_response = article_client.create(**payload)
    assert_api_success(create_response)

    article_id = article_client.find_id_by_title(payload["title"])
    try:
        detail_response = article_client.detail(article_id)
        detail_body = assert_api_success(detail_response)
        assert detail_body["data"]["title"] == payload["title"]
    finally:
        article_client.remove(article_id)


@pytest.mark.api
def test_create_article_title_too_short(article_client, category_id):
    payload = article_payload(category_id, title="短")

    response = article_client.create(**payload)

    assert_api_error(response, expected_status=(400,))


@pytest.mark.api
def test_article_list(article_client):
    response = article_client.list_articles(page=1, page_size=5)
    body = assert_api_success(response)

    assert body.get("data") is not None


@pytest.mark.api
def test_update_article_title(article_client, created_article):
    new_title = unique_title("自动化测试文章-已编辑")

    response = article_client.update(created_article, title=new_title)
    body = assert_api_success(response)
    assert body["data"]["title"] == new_title

    detail = assert_api_success(article_client.detail(created_article))
    assert detail["data"]["title"] == new_title


@pytest.mark.api
def test_delete_article_then_detail_404(article_client, category_id):
    payload = article_payload(category_id)
    assert_api_success(article_client.create(**payload))
    article_id = article_client.find_id_by_title(payload["title"])

    delete_body = assert_api_success(article_client.remove(article_id))
    assert delete_body["data"]["is_delete"] is True

    detail_response = article_client.detail(article_id)
    assert detail_response.status_code == 404, detail_response.text


@pytest.mark.api
def test_draft_article_lifecycle(article_client, category_id):
    """草稿不在公开列表，能在我的草稿里看到；发布后才进入公开列表。"""
    payload = article_payload(category_id, status="draft")
    assert_api_success(article_client.create(**payload))
    article_id = article_client.find_id_by_title(payload["title"], status="draft")

    try:
        drafts = article_client.my_drafts().json()
        assert any(item["id"] == article_id for item in drafts["results"])

        public = article_client.list_articles(search=payload["title"], page_size=10).json()
        assert all(
            item["title"] != payload["title"]
            for item in public["data"]["results"]
        )

        assert_api_success(article_client.update(article_id, status="published"))
        assert article_client.find_id_by_title(payload["title"]) == article_id
    finally:
        article_client.remove(article_id)


@pytest.mark.api
def test_like_article_twice_rejected(article_client, created_article):
    assert_api_success(article_client.like(created_article))
    assert assert_api_success(article_client.check_like(created_article))["data"]["is_liked"] is True

    assert_api_error(article_client.like(created_article), expected_status=(400,))

    assert_api_success(article_client.unlike(created_article))
    assert assert_api_success(article_client.check_like(created_article))["data"]["is_liked"] is False


@pytest.mark.api
def test_collect_and_uncollect_article(article_client, created_article):
    assert_api_success(article_client.collect(created_article))
    assert assert_api_success(article_client.check_collect(created_article))["data"]["is_collected"] is True

    assert_api_success(article_client.uncollect(created_article))
    assert assert_api_success(article_client.check_collect(created_article))["data"]["is_collected"] is False


@pytest.mark.api
def test_search_article(article_client, category_id):
    keyword = "自动化搜索"
    payload = article_payload(category_id, title=unique_title(keyword))
    assert_api_success(article_client.create(**payload))
    article_id = article_client.find_id_by_title(payload["title"])

    try:
        body = assert_api_success(article_client.search(keyword))
        assert article_id in [item["id"] for item in body["data"]["results"]]
    finally:
        article_client.remove(article_id)


@pytest.mark.api
def test_private_article_hidden_from_public_list(article_client, category_id):
    title = unique_title("自动化测试私密")
    payload = article_payload(category_id, title=title)
    payload["is_private"] = True

    assert_api_success(article_client.create(**payload))

    # 私密文章不进公开列表，只能从「我的文章」里定位
    mine = article_client.my_articles().json()
    article_id = next((item["id"] for item in mine["results"] if item["title"] == title), None)
    assert article_id, "私密文章应出现在我的文章列表"

    try:
        detail = assert_api_success(article_client.detail(article_id))
        assert detail["data"]["is_private"] is True

        public = article_client.list_articles(search=title, page_size=10).json()
        assert all(
            item["title"] != title for item in public["data"]["results"]
        ), "私密文章不应出现在公开列表"

        anonymous = ApiClient(
            settings.api_url,
            settings.api_timeout,
            verify_ssl=settings.verify_ssl,
        )
        try:
            response = anonymous.get(f"/api/articles/{article_id}/")
            assert response.status_code in (400, 401, 403, 404), response.text
        finally:
            anonymous.close()
    finally:
        article_client.remove(article_id)


@pytest.mark.api
def test_hot_articles(article_client):
    body = assert_api_success(article_client.hot())

    assert isinstance(body["data"], list)


@pytest.mark.api
def test_article_archive(article_client):
    body = assert_api_success(article_client.archive())

    assert isinstance(body["data"], list)
    for year in body["data"]:
        assert "year" in year and "months" in year


@pytest.mark.api
def test_article_audit_approve_and_reject(article_client, created_article):
    """管理员审核：拒绝 → is_audit=False，通过 → is_audit=True。"""
    rejected = assert_api_success(article_client.reject(created_article))
    assert rejected["data"]["is_audit"] is False

    approved = assert_api_success(article_client.approve(created_article))
    assert approved["data"]["is_audit"] is True
