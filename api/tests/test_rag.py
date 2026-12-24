import pytest

from common.assertions import assert_api_error, assert_api_success


@pytest.mark.api
def test_rag_empty_question(rag_client):
    response = rag_client.ask("   ")

    assert_api_error(response, expected_status=(400,))


@pytest.mark.integration
@pytest.mark.api
def test_rag_ask(rag_client):
    body = assert_api_success(rag_client.ask("什么是 RAG？"))

    assert body["data"].get("answer"), f"RAG 未返回答案: {body}"


@pytest.mark.api
def test_rag_session_lifecycle(rag_client):
    """新建会话 → 出现在列表 → 消息为空 → 删除。不依赖 LLM。"""
    created = assert_api_success(rag_client.create_session())
    session_id = created["data"]["id"]

    try:
        listed = assert_api_success(rag_client.list_sessions())
        assert session_id in [item["id"] for item in listed["data"]]

        messages = assert_api_success(rag_client.session_messages(session_id))
        assert isinstance(messages["data"], list)
    finally:
        assert_api_success(rag_client.delete_session(session_id))


@pytest.mark.api
def test_rag_session_requires_login(api_client):
    response = api_client.post("/api/rag/sessions/")

    assert response.status_code in (401, 403), response.text
