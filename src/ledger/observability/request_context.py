import structlog


def get_request_id() -> str | None:
    """The ID bound by the request middleware, or None outside a request."""
    request_id = structlog.contextvars.get_contextvars().get("request_id")
    return request_id if isinstance(request_id, str) else None
