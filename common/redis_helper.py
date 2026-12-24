import pickle

import redis

from common.config import settings


def _client():
    return redis.Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password or None,
        db=settings.redis_db,
        socket_connect_timeout=3,
        socket_timeout=3,
        decode_responses=True,
    )


def _key(name: str) -> str:
    """还原 Django 默认缓存 key：{KEY_PREFIX}:{VERSION}:{USER_CACHE_PREFIX}{name}"""
    return (
        f"{settings.cache_key_prefix}:{settings.cache_version}:"
        f"{settings.user_cache_prefix}{name}"
    )


def seed_login_code(phone: str, code: str = "123456", ttl: int = 300):
    """模拟短信验证码已发送，直接写入 Django cache 使用的 Redis key。

    后端用 django_redis 的默认 pickle 序列化，直接写裸字符串会被读成 int，
    导致 code != cached_code，所以必须写入同样格式的 pickle 字节。
    """
    client = _client()
    try:
        client.set(_key(f"login_code:{phone}"), pickle.dumps(code), ex=ttl)
    finally:
        client.close()


def clear_login_locks(phone: str):
    """清理登录请求锁和登录状态锁，避免测试之间互相影响。"""
    client = _client()
    try:
        client.delete(
            _key(f"login_req_lock:{phone}"),
            _key(f"login_status_lock:{phone}"),
        )
    finally:
        client.close()


def clear_throttles():
    """清空 DRF 限流计数。

    后端登录限流 5/分钟、发文限流 5/小时，自动化测试很容易被误伤成 429。
    """
    client = _client()
    try:
        pattern = f"{settings.cache_key_prefix}:{settings.cache_version}:*throttle*"
        keys = list(client.scan_iter(match=pattern, count=500))
        if keys:
            client.delete(*keys)
    finally:
        client.close()
