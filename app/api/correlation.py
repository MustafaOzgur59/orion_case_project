import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from starlette.requests import Request


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, header_name: str = "X-Request-ID"):
        super().__init__(app)
        self.header_name = header_name

    async def dispatch(self, request: Request, call_next):
        cid = request.headers.get(self.header_name) or str(uuid.uuid4())
        request.state.request_id = cid
        response = await call_next(request)
        response.headers[self.header_name] = cid
        return response
