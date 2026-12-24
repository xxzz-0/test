import pytest

from api.clients.comment import CommentClient
from common.assertions import assert_api_error, assert_api_success
from common.config import settings
from common.data_factory import unique_comment


@pytest.mark.api
def test_create_comment(comment_client, created_article):
    content = unique_comment()
    response = comment_client.create(created_article, content)
    body = assert_api_success(response, expected_codes=(200, 201))

    comment_uuid = body["data"]["uuid"]
    try:
        assert body["data"]["content"] == content
    finally:
        comment_client.remove(comment_uuid)


@pytest.mark.api
def test_duplicate_comment_rejected(temp_user_client, created_article):
    """非文章作者单日对同一文章只能评论一次。

    后端规则是 `if user.id != article.user.id` 才拦截，
    所以这里用临时注册用户去评论管理员创建的文章。
    """
    commenter = CommentClient(
        settings.api_url,
        settings.api_timeout,
        session=temp_user_client.session,
        verify_ssl=settings.verify_ssl,
    )

    first = commenter.create(created_article, unique_comment())
    first_body = assert_api_success(first, expected_codes=(200, 201))
    comment_uuid = first_body["data"]["uuid"]

    try:
        second = commenter.create(created_article, unique_comment())
        assert_api_error(second, expected_status=(400,))
    finally:
        commenter.remove(comment_uuid)


@pytest.mark.api
def test_reply_comment(comment_client, created_article):
    parent = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )
    parent_uuid = parent["data"]["uuid"]
    reply_uuid = None

    try:
        reply = assert_api_success(
            comment_client.reply(parent_uuid, unique_comment("自动化测试回复")),
            expected_codes=(200, 201),
        )
        reply_uuid = reply["data"]["uuid"]
        assert reply["data"]["level"] == 2, reply
    finally:
        if reply_uuid:
            comment_client.remove(reply_uuid)
        comment_client.remove(parent_uuid)


@pytest.mark.api
def test_comment_like_and_unlike(comment_client, created_article):
    created = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )
    comment_uuid = created["data"]["uuid"]

    try:
        assert_api_success(comment_client.like(comment_uuid))
        assert_api_success(comment_client.unlike(comment_uuid))
    finally:
        comment_client.remove(comment_uuid)


@pytest.mark.api
def test_comment_list_and_stats(comment_client, created_article):
    created = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )
    comment_uuid = created["data"]["uuid"]

    try:
        listed = assert_api_success(comment_client.list_comments(article_id=created_article))
        assert comment_uuid in [item["uuid"] for item in listed["data"]["results"]]

        stats = assert_api_success(comment_client.stats(created_article))
        assert stats["data"]["total_count"] >= 1
    finally:
        comment_client.remove(comment_uuid)


@pytest.mark.api
def test_comment_delete_then_gone(comment_client, created_article):
    created = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )
    comment_uuid = created["data"]["uuid"]

    delete_body = assert_api_success(comment_client.remove(comment_uuid))
    assert delete_body["data"]["is_delete"] is True

    # 评论详情接口返回裸对象，没有 code/msg 包裹，直接用状态码断言
    detail_response = comment_client.detail(comment_uuid)
    assert detail_response.status_code == 404, detail_response.text


@pytest.mark.api
def test_report_comment(comment_client, created_article):
    """举报后评论被隐藏，且 24 小时内不能重复举报。"""
    created = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )
    comment_uuid = created["data"]["uuid"]
    reason = "这是一条自动化测试举报理由"

    try:
        assert_api_error(
            comment_client.report(comment_uuid, "太短"),
            expected_status=(400,),
        )

        body = assert_api_success(
            comment_client.report(comment_uuid, reason),
            expected_codes=(201,),
        )
        assert body["data"]["uuid"] == comment_uuid

        assert_api_error(
            comment_client.report(comment_uuid, reason),
            expected_status=(400,),
        )
    finally:
        comment_client.remove(comment_uuid)


@pytest.mark.api
def test_comment_nesting_limit_three_levels(comment_client, created_article):
    """最多三级：1 → 2 → 3 可发，第 4 级被拒。"""
    level1 = assert_api_success(
        comment_client.create(created_article, unique_comment("层级1")),
        expected_codes=(200, 201),
    )
    uuid1 = level1["data"]["uuid"]

    level2 = assert_api_success(
        comment_client.reply(uuid1, unique_comment("层级2")),
        expected_codes=(200, 201),
    )
    uuid2 = level2["data"]["uuid"]

    level3 = assert_api_success(
        comment_client.reply(uuid2, unique_comment("层级3")),
        expected_codes=(200, 201),
    )
    uuid3 = level3["data"]["uuid"]

    try:
        assert level3["data"]["level"] == 3, level3
        assert_api_error(
            comment_client.reply(uuid3, unique_comment("层级4")),
            expected_status=(400,),
        )
    finally:
        for comment_uuid in (uuid3, uuid2, uuid1):
            comment_client.remove(comment_uuid)


@pytest.mark.api
def test_toggle_show_comment(comment_client, created_article):
    """管理员切换评论显示状态：隐藏 → 显示。"""
    created = assert_api_success(
        comment_client.create(created_article, unique_comment()),
        expected_codes=(200, 201),
    )
    comment_uuid = created["data"]["uuid"]

    try:
        hidden = assert_api_success(comment_client.toggle_show(comment_uuid))
        assert hidden["data"]["is_show"] is False

        shown = assert_api_success(comment_client.toggle_show(comment_uuid))
        assert shown["data"]["is_show"] is True
    finally:
        comment_client.remove(comment_uuid)
