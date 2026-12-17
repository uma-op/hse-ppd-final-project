from redis import Redis

from app.config import settings

# decode_responses отдаёт str, а не bytes, чтобы id пользователя читался без decode.
redis_client = Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    decode_responses=True,
    socket_connect_timeout=2,
)
