import pytest
from jsonschema import validate

from api.schemas import contracts
from common.assertions import assert_api_success
from common.data_factory import unique_comment


@pytest.mark.api
def test_article_detail_contract(article_client, created_article):
    body = assert_api_success(article_client.detail(created_article))

    validate(instance=body, schema=contracts.ARTICLE_DETAIL)


@pytest.mark.api
def test_article_list_contract(article_client):
    body = assert_api_success(article_client.list_articles(page=1, page_size=5))

    validate(instance=body, schema=contracts.ARTICLE_LIST)


@pytest.mark.api
def test_comment_create_contract(comment_client, created_article):
    body = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )

    try:
        validate(instance=body, schema=contracts.COMMENT_CREATE)
    finally:
        comment_client.remove(body["data"]["uuid"])


@pytest.mark.api
def test_current_user_contract(auth_client):
    body = assert_api_success(auth_client.me())

    validate(instance=body, schema=contracts.CURRENT_USER)
