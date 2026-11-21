import json
import logging
import time
import uuid
from datetime import datetime

from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

REQUEST_ID_HEADER = "HTTP_X_REQUEST_ID"
RESPONSE_ID_HEADER = "X-Request-ID"
REQUEST_CONTEXT_KEYS = (
    "request_id",
    "method",
    "path",
    "status",
    "duration_ms",
    "user_id",
)

logger = logging.getLogger("core.request")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "timestamp": datetime.fromtimestamp(record.created).astimezone().isoformat(
                timespec="milliseconds"
            ),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key in REQUEST_CONTEXT_KEYS:
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack"] = self.formatStack(record.stack_info)
        return json.dumps(payload, ensure_ascii=False)


class RequestIDMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.request_id = request.META.get(REQUEST_ID_HEADER) or str(uuid.uuid4())
        request._log_start_time = time.perf_counter()

    def process_response(self, request, response):
        request_id = getattr(request, "request_id", None)
        if request_id:
            response[RESPONSE_ID_HEADER] = request_id
            if self._should_log(request):
                started = getattr(request, "_log_start_time", None)
                duration_ms = (
                    round((time.perf_counter() - started) * 1000, 2)
                    if started is not None
                    else None
                )
                user = getattr(request, "user", None)
                user_id = (
                    user.pk if getattr(user, "is_authenticated", False) else None
                )
                logger.info(
                    "request completed",
                    extra={
                        "request_id": request_id,
                        "method": request.method,
                        "path": request.path,
                        "status": response.status_code,
                        "duration_ms": duration_ms,
                        "user_id": user_id,
                    },
                )
        return response

    @staticmethod
    def _should_log(request):
        prefixes = tuple(
            f"{prefix.rstrip('/')}/"
            for prefix in (
                getattr(settings, "STATIC_URL", ""),
                getattr(settings, "MEDIA_URL", ""),
            )
            if prefix
        )
        return not prefixes or not request.path.startswith(prefixes)
