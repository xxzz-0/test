import random
import uuid


def unique_title(prefix="自动化测试文章"):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def unique_comment(prefix="自动化测试评论"):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def unique_phone():
    """生成 11 位随机手机号，用于注册临时用户。"""
    return "138" + "".join(random.choices("0123456789", k=8))


# 1x1 透明 PNG，用于上传接口测试
PNG_1PX = bytes.fromhex(
    "89504E470D0A1A0A0000000D49484452000000010000000108060000001F15C489"
    "0000000A49444154789C63000100000500010D0A2DB40000000049454E44AE426082"
)


def image_file(prefix="autotest"):
    """构造 requests 的 files 参数：1x1 PNG。"""
    name = f"{prefix}-{uuid.uuid4().hex[:8]}.png"
    return name, PNG_1PX, "image/png"


def article_payload(category_id, title=None, status="published"):
    return {
        "title": title or unique_title(),
        "content": "<p>这是自动化测试创建的文章内容。</p>",
        "category_id": category_id,
        "status": status,
    }
