"""Minimal search API with server-side input validation."""

from __future__ import annotations

import json
import re
import unicodedata
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Final

MIN_SEARCH_LENGTH: Final = 1
MAX_SEARCH_LENGTH: Final = 100
MAX_REQUEST_BYTES: Final = 1024
ALLOWED_PUNCTUATION: Final = frozenset(" .,'_+#&()/-")


class ValidationError(ValueError):
    """Raised when untrusted input does not satisfy the search-term contract."""


def validate_search_term(value: object) -> str:
    """Return a canonical search term or raise a generic validation error."""
    if not isinstance(value, str):
        raise ValidationError("The search term must be text.")

    normalized = unicodedata.normalize("NFKC", value)

    if any(unicodedata.category(character) in {"Cc", "Cf"} for character in normalized):
        raise ValidationError("The search term contains unsupported characters.")

    normalized = re.sub(r" +", " ", normalized.strip())

    if len(normalized) < MIN_SEARCH_LENGTH:
        raise ValidationError("Enter a search term.")

    if len(normalized) > MAX_SEARCH_LENGTH:
        raise ValidationError(f"Use no more than {MAX_SEARCH_LENGTH} characters.")

    for character in normalized:
        category = unicodedata.category(character)
        if category[0] not in {"L", "M", "N"} and character not in ALLOWED_PUNCTUATION:
            raise ValidationError("The search term contains unsupported characters.")

    return normalized


class SearchRequestHandler(BaseHTTPRequestHandler):
    server_version = "SearchAPI/1.0"
    sys_version = ""

    def _send_json(self, status: HTTPStatus, payload: dict[str, object]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        if self.path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok"})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

    def do_POST(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        if self.path != "/api/search":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})
            return

        content_type = self.headers.get_content_type()
        if content_type != "application/json":
            self._send_json(
                HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
                {"error": "Content-Type must be application/json."},
            )
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid request."})
            return

        if content_length <= 0 or content_length > MAX_REQUEST_BYTES:
            self._send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Invalid request size."})
            return

        try:
            payload = json.loads(self.rfile.read(content_length))
            if not isinstance(payload, dict) or set(payload) != {"term"}:
                raise ValidationError("Invalid request fields.")
            term = validate_search_term(payload["term"])
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON request."})
            return
        except ValidationError as error:
            self._send_json(HTTPStatus.UNPROCESSABLE_ENTITY, {"error": str(error)})
            return

        self._send_json(HTTPStatus.OK, {"term": term, "message": "Search term accepted."})

    def log_message(self, format_string: str, *args: object) -> None:
        # Log request metadata only; never log the untrusted search term.
        super().log_message(format_string, *args)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), SearchRequestHandler).serve_forever()
