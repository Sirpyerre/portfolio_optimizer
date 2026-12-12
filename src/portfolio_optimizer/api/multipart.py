import asyncio
from dataclasses import dataclass

from fastapi import Request
from python_multipart import MultipartParser
from python_multipart.exceptions import MultipartParseError
from python_multipart.multipart import parse_options_header

from portfolio_optimizer.application.errors import (
    invalid_parameters,
    resource_limit,
    unsupported_format,
)
from portfolio_optimizer.infrastructure.config import Settings

FIELDS = {b"file", b"risk_level", b"max_weight"}
HEADER_LIMIT = 8192
PARAMETER_LIMIT = 256


@dataclass(frozen=True)
class Upload:
    file: bytes
    risk: str
    cap: str


class FormParts:
    def __init__(self, max_file_bytes: int) -> None:
        self.max_file_bytes = max_file_bytes
        self.values: dict[bytes, bytes] = {}
        self.headers: dict[bytes, bytes] = {}
        self.header_field = bytearray()
        self.header_value = bytearray()
        self.header_size = 0
        self.value = bytearray()
        self.name = b""
        self.ended = False

    def begin(self) -> None:
        self.headers.clear()
        self.header_field.clear()
        self.header_value.clear()
        self.header_size = 0
        self.value.clear()
        self.name = b""

    def append_header(self, target: bytearray, data: bytes, start: int, end: int) -> None:
        self.header_size += end - start
        if self.header_size > HEADER_LIMIT:
            raise resource_limit(413)
        target.extend(data[start:end])

    def field(self, data: bytes, start: int, end: int) -> None:
        self.append_header(self.header_field, data, start, end)

    def header(self, data: bytes, start: int, end: int) -> None:
        self.append_header(self.header_value, data, start, end)

    def header_end(self) -> None:
        field = bytes(self.header_field).lower()
        if field in self.headers:
            raise invalid_parameters()
        self.headers[field] = bytes(self.header_value)
        self.header_field.clear()
        self.header_value.clear()

    def headers_finished(self) -> None:
        disposition, options = parse_options_header(self.headers.get(b"content-disposition"))
        self.name = options.get(b"name", b"")
        if (
            disposition.lower() != b"form-data"
            or self.name not in FIELDS
            or self.name in self.values
        ):
            raise invalid_parameters()
        if self.name == b"file":
            media_type, _ = parse_options_header(self.headers.get(b"content-type"))
            if media_type.lower() not in (b"", b"text/csv", b"application/octet-stream"):
                raise unsupported_format()
        elif b"filename" in options:
            raise invalid_parameters()

    def data(self, data: bytes, start: int, end: int) -> None:
        limit = self.max_file_bytes if self.name == b"file" else PARAMETER_LIMIT
        if len(self.value) + end - start > limit:
            raise resource_limit(413)
        self.value.extend(data[start:end])

    def part_end(self) -> None:
        self.values[self.name] = bytes(self.value)

    def finish(self) -> None:
        self.ended = True

    def build(self) -> Upload:
        if not self.ended or self.values.keys() != FIELDS:
            raise invalid_parameters()
        try:
            return Upload(
                self.values[b"file"],
                self.values[b"risk_level"].decode("ascii"),
                self.values[b"max_weight"].decode("ascii"),
            )
        except UnicodeDecodeError as exc:
            raise invalid_parameters() from exc


async def receive_upload(request: Request, settings: Settings) -> Upload:
    content_type, options = parse_options_header(request.headers.get("content-type"))
    if content_type.lower() != b"multipart/form-data":
        raise unsupported_format()
    boundary = options.get(b"boundary")
    if not boundary or len(boundary) > 70:
        raise invalid_parameters()
    content_length = request.headers.get("content-length")
    if content_length is not None:
        if (
            not content_length.isascii()
            or not content_length.isdecimal()
            or len(content_length) > 20
        ):
            raise invalid_parameters()
        if int(content_length) > settings.max_body_bytes:
            raise resource_limit(413)
    parts = FormParts(settings.max_file_bytes)
    parser = MultipartParser(
        boundary,
        {
            "on_part_begin": parts.begin,
            "on_header_field": parts.field,
            "on_header_value": parts.header,
            "on_header_end": parts.header_end,
            "on_headers_finished": parts.headers_finished,
            "on_part_data": parts.data,
            "on_part_end": parts.part_end,
            "on_end": parts.finish,
        },
    )
    size = 0
    try:
        async with asyncio.timeout(settings.receive_timeout):
            async for chunk in request.stream():
                size += len(chunk)
                if size > settings.max_body_bytes:
                    raise resource_limit(413)
                parser.write(chunk)
            parser.finalize()
    except TimeoutError as exc:
        raise resource_limit(503) from exc
    except MultipartParseError as exc:
        raise invalid_parameters() from exc
    return parts.build()
