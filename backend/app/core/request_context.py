"""The request id of the request being handled (set by the request-id middleware, read by the logs)."""

from contextvars import ContextVar

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")
