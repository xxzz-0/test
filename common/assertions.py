def assert_api_success(response, expected_codes=(200, 201)):
    """断言接口成功，并返回解析后的 JSON。"""
    assert response.status_code < 400, (
        f"HTTP {response.status_code}: {response.text[:500]}"
    )
    body = response.json()
    assert body.get("code") in expected_codes, f"业务码异常: {body}"
    return body


def assert_api_error(response, expected_status=(400, 401, 403)):
    """断言接口返回业务错误。"""
    assert response.status_code in expected_status, (
        f"预期 HTTP {expected_status}，实际 {response.status_code}: {response.text[:500]}"
    )
    body = response.json()
    assert body.get("code") != 200, f"预期失败但返回成功: {body}"
    return body
