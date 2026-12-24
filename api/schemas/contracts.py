"""接口响应契约（JSON Schema）。

作用：把前后端约定的字段结构固化成断言，后端字段改名/类型变化会立刻失败，
比单纯的 status_code 断言更能发现回归。
"""

PAGINATION = {
    "type": "object",
    "required": ["count", "results"],
    "properties": {
        "count": {"type": "integer"},
        "results": {"type": "array"},
    },
}

ARTICLE_DETAIL = {
    "type": "object",
    "required": ["code", "msg", "data"],
    "properties": {
        "code": {"type": "integer"},
        "msg": {"type": "string"},
        "data": {
            "type": "object",
            "required": [
                "id",
                "title",
                "content",
                "created_at",
                "like_count",
                "collect_count",
            ],
            "properties": {
                "id": {"type": "integer"},
                "title": {"type": "string"},
                "content": {"type": "string"},
                "created_at": {"type": "string"},
                "like_count": {"type": "integer"},
                "collect_count": {"type": "integer"},
            },
        },
    },
}

ARTICLE_LIST = {
    "type": "object",
    "required": ["code", "msg", "data"],
    "properties": {
        "code": {"type": "integer"},
        "data": {
            "type": "object",
            "required": ["count", "results"],
            "properties": {
                "count": {"type": "integer"},
                "results": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["id", "title"],
                        "properties": {
                            "id": {"type": "integer"},
                            "title": {"type": "string"},
                        },
                    },
                },
            },
        },
    },
}

COMMENT_CREATE = {
    "type": "object",
    "required": ["code", "msg", "data"],
    "properties": {
        "code": {"type": "integer"},
        "data": {
            "type": "object",
            "required": ["uuid", "content", "level", "article"],
            "properties": {
                "uuid": {"type": "string"},
                "content": {"type": "string"},
                "level": {"type": "integer"},
                "article": {
                    "type": "object",
                    "required": ["id", "title"],
                },
            },
        },
    },
}

CURRENT_USER = {
    "type": "object",
    "required": ["code", "msg", "data"],
    "properties": {
        "code": {"type": "integer"},
        "data": {
            "type": "object",
            "required": ["id", "phone", "nickname", "is_active"],
            "properties": {
                "id": {"type": "integer"},
                "phone": {"type": "string"},
                "nickname": {"type": "string"},
                "is_active": {"type": "boolean"},
            },
        },
    },
}
