"""HTTPS-only DNS-pinned HTTP client, redirect guards, retries, and secret redaction."""

import threading
from typing import Any

from .constants import (
    DISCOVERY_TIMEOUT_SECONDS,
    GENERATE_TIMEOUT_SECONDS,
    MAX_HTTP_RETRIES,
    MAX_IMAGE_BYTES,
    MAX_IMAGE_REDIRECTS,
    MAX_JSON_BYTES,
    MAX_RETRY_AFTER_SECONDS,
    MULTIPART_CTYPE_RE,
    MULTIPART_FILE_RE,
    MULTIPART_NAME_RE,
    NAT64_PREFIX_INT,
    SECRET_TOKEN_RE,
    UserError,
)

_HTTP_INIT_LOCK = threading.Lock()
_LAZY_HTTP_NAMES = (
    "urllib",
    "_PinnedHTTPSConnection",
    "_PinnedHTTPSHandler",
    "_NoRedirectHandler",
    "_SafeImageRedirectHandler",
)


def _redact_secrets(text, secrets=()):
    """Scrub active secret values and common API token patterns from error messages."""
    redacted = str(text)
    for secret in secrets:
        if isinstance(secret, str):
            raw = secret.strip()
            if raw.lower().startswith("bearer "):
                token = raw.split(None, 1)[1].strip()
                if len(token) >= 6:
                    redacted = redacted.replace(token, "[REDACTED]")
            if len(raw) >= 6:
                redacted = redacted.replace(raw, "[REDACTED]")
    return SECRET_TOKEN_RE.sub("[REDACTED]", redacted)


def assert_https_url(url):
    """Reject non-HTTPS URLs, empty hosts, or embedded userinfo credentials."""
    import urllib.parse

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise UserError(f'Refusing non-HTTPS URL "{url}".')
    if parsed.username is not None or parsed.password is not None:
        raise UserError(f'Refusing URL with embedded credentials "{url}".')
    return parsed


def _resolve_public_https_ips(url, resolver=None):
    """Validate an HTTPS URL resolves solely to global unicast public IP addresses."""
    import ipaddress
    import socket

    parsed = assert_https_url(url)
    host = (parsed.hostname or "").lower()
    host_bare = host.rstrip(".")
    if not host_bare or host_bare == "localhost" or host_bare.endswith(".localhost"):
        raise UserError(f'Refusing local host URL "{url}".')

    port = parsed.port or 443
    if resolver is None:
        resolver = socket.getaddrinfo
    try:
        infos = resolver(host, port, type=socket.SOCK_STREAM)
    except OSError as err:
        raise UserError(f"Could not resolve {host}: {err}") from None

    if not infos:
        raise UserError(f"No IP addresses resolved for {host}.")

    validated_ips = []
    for info in infos:
        addr_raw = info[4][0].split("%", 1)[0]
        try:
            ip_obj = ipaddress.ip_address(addr_raw)
        except ValueError:
            raise UserError(f'Invalid resolved IP address "{addr_raw}" for {host}.') from None
        check_ip: ipaddress.IPv4Address | ipaddress.IPv6Address
        if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped:
            check_ip = ip_obj.ipv4_mapped
        elif isinstance(ip_obj, ipaddress.IPv6Address) and (int(ip_obj) >> 32) == NAT64_PREFIX_INT:
            check_ip = ipaddress.IPv4Address(int(ip_obj) & 0xFFFFFFFF)
        else:
            check_ip = ip_obj
        if not check_ip.is_global or check_ip.is_multicast:
            raise UserError(f'Refusing non-public IP {addr_raw} for "{host}".')
        validated_ips.append(addr_raw)
    return parsed, validated_ips


def assert_public_https_url(url, resolver=None):
    """Ensure an HTTPS URL resolves only to global public IP addresses."""
    parsed, _ = _resolve_public_https_ips(url, resolver=resolver)
    return parsed


def _init_http_handlers() -> None:
    """Lazily import urllib/http/socket/ssl and bind handler classes once."""
    if "_NoRedirectHandler" in globals():
        return
    with _HTTP_INIT_LOCK:
        if "_NoRedirectHandler" in globals():
            return
        _do_init_http_handlers()


def _do_init_http_handlers() -> None:
    import http.client as _http_client
    import socket as _socket
    import ssl as _ssl
    import urllib as _urllib
    import urllib.error as _urllib_error
    import urllib.parse as _urllib_parse
    import urllib.request as _urllib_request

    class _PinnedHTTPSConnection(_http_client.HTTPSConnection):
        """HTTPS connection pinned to a pre-validated IP while keeping TLS SNI/cert hostname."""

        def __init__(self, host, pinned_ip=None, **kwargs):
            super().__init__(host, **kwargs)
            self._pinned_ip = pinned_ip

        def connect(self):
            target_host = self._pinned_ip or self.host
            source_address = getattr(self, "source_address", None)
            sock = _socket.create_connection((target_host, self.port), self.timeout, source_address)
            if getattr(self, "_tunnel_host", None):
                self.sock = sock
                self._tunnel()  # type: ignore[attr-defined]
            context = getattr(self, "_context", None) or _ssl.create_default_context()
            self.sock = context.wrap_socket(sock, server_hostname=self.host)

    class _PinnedHTTPSHandler(_urllib_request.HTTPSHandler):
        """Open HTTPS connections using DNS-pinned IP addresses populated during SSRF checks."""

        def __init__(self, ip_map, **kwargs):
            super().__init__(**kwargs)
            self._ip_map = ip_map

        def https_open(self, req):
            hostname = (_urllib_parse.urlparse(req.full_url).hostname or "").lower()
            pinned_ip = self._ip_map.get(hostname)
            if not pinned_ip:
                raise UserError(f'No validated IP pinned for "{hostname}".')

            def _factory(host, **kwargs):
                return _PinnedHTTPSConnection(host, pinned_ip=pinned_ip, **kwargs)

            return self.do_open(_factory, req, context=getattr(self, "_context", None))

    class _NoRedirectHandler(_urllib_request.HTTPRedirectHandler):
        """Block all HTTP redirects on authenticated API requests."""

        def redirect_request(self, req, fp, code, msg, headers, newurl):
            raise UserError("Refusing HTTP redirect on authenticated API request.")

    class _SafeImageRedirectHandler(_urllib_request.HTTPRedirectHandler):
        """Validate redirect targets, pin resolved IPs, and strip credentials on downloads."""

        def __init__(self, resolver=None, ip_map=None):
            super().__init__()
            self.resolver = _socket.getaddrinfo if resolver is None else resolver
            self.ip_map = ip_map if ip_map is not None else {}
            self.hops = 0

        def redirect_request(self, req, fp, code, msg, headers, newurl):
            self.hops += 1
            if self.hops > MAX_IMAGE_REDIRECTS:
                raise UserError("Too many redirects while downloading image.")
            parsed, ips = _resolve_public_https_ips(newurl, resolver=self.resolver)
            host = (parsed.hostname or "").lower()
            self.ip_map[host] = ips[0]
            redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
            if redirected is not None:
                for hdr in list(redirected.headers.keys()):
                    if hdr.lower() in ("authorization", "x-goog-api-key"):
                        redirected.headers.pop(hdr, None)
                for hdr in list(redirected.unredirected_hdrs.keys()):
                    if hdr.lower() in ("authorization", "x-goog-api-key"):
                        redirected.unredirected_hdrs.pop(hdr, None)
            return redirected

    globals().update(
        {
            "urllib": _urllib,
            "_http_client": _http_client,
            "_urllib_error": _urllib_error,
            "_urllib_parse": _urllib_parse,
            "_urllib_request": _urllib_request,
            "_PinnedHTTPSConnection": _PinnedHTTPSConnection,
            "_PinnedHTTPSHandler": _PinnedHTTPSHandler,
            "_NoRedirectHandler": _NoRedirectHandler,
            "_SafeImageRedirectHandler": _SafeImageRedirectHandler,
        }
    )


def __getattr__(name: str) -> Any:
    if name in _LAZY_HTTP_NAMES:
        _init_http_handlers()
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _read_bounded(response, max_bytes, label):
    """Read an HTTP response stream up to max_bytes, failing if exceeded or compressed."""
    headers = getattr(response, "headers", None)
    encoding = (headers.get("Content-Encoding") or "").strip().lower() if headers else ""
    if encoding and encoding != "identity":
        raise UserError(f'{label} used unsupported Content-Encoding "{encoding}".')
    data = response.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise UserError(f"{label} exceeded maximum allowed size of {max_bytes} bytes.")
    return data


def _parse_retry_after(headers, max_delay=MAX_RETRY_AFTER_SECONDS):
    """Parse Retry-After seconds or HTTP-date header, clamped to [0, max_delay]."""
    if not headers:
        return None
    raw = headers.get("Retry-After")
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    try:
        delay = float(text)
    except ValueError:
        from datetime import datetime, timezone
        from email.utils import parsedate_to_datetime

        try:
            target = parsedate_to_datetime(text)
            if target.tzinfo is None:
                target = target.replace(tzinfo=timezone.utc)
            delay = (target - datetime.now(timezone.utc)).total_seconds()
        except (TypeError, ValueError, OverflowError):
            return None
    return max(0.0, min(delay, max_delay))


def encode_multipart_form_data(
    fields: list[tuple[str, str]],
    files: list[tuple[str, str, str, bytes]],
    boundary: str | None = None,
) -> tuple[bytes, str]:
    """Build an RFC-clean multipart/form-data payload using only Python stdlib."""
    if boundary is None:
        import uuid

        token = f"visualkan-{uuid.uuid4().hex}"
    else:
        token = boundary
    chunks: list[bytes] = []
    for name, value in fields:
        safe_name = MULTIPART_NAME_RE.sub("_", str(name))
        chunks.append(
            f"--{token}\r\n"
            f'Content-Disposition: form-data; name="{safe_name}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )
    for field_name, filename, content_type, data in files:
        safe_field = MULTIPART_NAME_RE.sub("_", str(field_name))
        safe_file = MULTIPART_FILE_RE.sub("_", str(filename)) or "reference.png"
        safe_ctype = MULTIPART_CTYPE_RE.sub("", str(content_type)) or "application/octet-stream"
        chunks.append(
            f"--{token}\r\n"
            f'Content-Disposition: form-data; name="{safe_field}"; filename="{safe_file}"\r\n'
            f"Content-Type: {safe_ctype}\r\n\r\n".encode("utf-8")
        )
        chunks.append(data)
        chunks.append(b"\r\n")
    chunks.append(f"--{token}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={token}"


def _request_raw_json(
    method,
    url,
    raw_data=None,
    content_type=None,
    headers=None,
    timeout=DISCOVERY_TIMEOUT_SECONDS,
    retry_statuses=(),
    sleep_fn=None,
):
    """Perform an HTTPS request without redirects, with bounded retries and secret redaction."""
    import json

    _init_http_handlers()
    g = globals()
    http_client = g["_http_client"]
    urllib_mod = g["urllib"]
    urllib_error = g["_urllib_error"]

    parsed = assert_https_url(url)
    host = parsed.hostname
    secrets = list((headers or {}).values())
    opener = urllib_mod.request.build_opener(g["_NoRedirectHandler"]())

    for attempt in range(MAX_HTTP_RETRIES + 1):
        request = urllib_mod.request.Request(url, data=raw_data, method=method)
        if content_type:
            request.add_header("Content-Type", content_type)
        for key, value in (headers or {}).items():
            request.add_header(key, value)
        try:
            with opener.open(request, timeout=timeout) as response:
                text = _read_bounded(response, MAX_JSON_BYTES, f"{host} response").decode(
                    "utf-8", "replace"
                )
        except UserError:
            raise
        except urllib_error.HTTPError as error:
            if error.code in retry_statuses and attempt < MAX_HTTP_RETRIES:
                delay = _parse_retry_after(error.headers)
                if delay is None:
                    delay = float(2**attempt)
                if sleep_fn is None:
                    import time

                    sleep_fn = time.sleep
                sleep_fn(delay)
                continue
            try:
                detail = error.read(1024).decode("utf-8", "replace")
            except (OSError, http_client.HTTPException):
                detail = ""
            safe_detail = _redact_secrets(detail[:600], secrets)
            raise UserError(f"{host} returned {error.code}:\n{safe_detail}") from None
        except urllib_error.URLError as error:
            if method == "GET" and retry_statuses and attempt < MAX_HTTP_RETRIES:
                if sleep_fn is None:
                    import time

                    sleep_fn = time.sleep
                sleep_fn(float(2**attempt))
                continue
            safe_reason = _redact_secrets(error.reason, secrets)
            raise UserError(f"{host} could not be reached: {safe_reason}") from None
        except (TimeoutError, http_client.HTTPException, OSError) as error:
            if method == "GET" and retry_statuses and attempt < MAX_HTTP_RETRIES:
                if sleep_fn is None:
                    import time

                    sleep_fn = time.sleep
                sleep_fn(float(2**attempt))
                continue
            safe_err = _redact_secrets(error, secrets)
            raise UserError(f"{host} request failed: {safe_err}") from None

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            safe_text = _redact_secrets(text[:300], secrets)
            raise UserError(f"{host} returned a response that is not JSON:\n{safe_text}") from None

    raise UserError(f"{host} request exhausted retries.")


def _request_json(
    method,
    url,
    body=None,
    headers=None,
    timeout=DISCOVERY_TIMEOUT_SECONDS,
    retry_statuses=(),
    sleep_fn=None,
):
    """Perform an HTTPS JSON request without redirects, with bounded retries and secret redaction."""
    if body is not None:
        import json

        data = json.dumps(body).encode("utf-8")
    else:
        data = None
    return _request_raw_json(
        method,
        url,
        raw_data=data,
        content_type="application/json" if data is not None else None,
        headers=headers,
        timeout=timeout,
        retry_statuses=retry_statuses,
        sleep_fn=sleep_fn,
    )


def post_multipart(
    url,
    fields,
    files,
    headers=None,
    timeout=GENERATE_TIMEOUT_SECONDS,
    sleep_fn=None,
):
    """Perform an HTTPS multipart/form-data POST without redirects, retrying HTTP 429 only."""
    raw_data, content_type = encode_multipart_form_data(fields, files)
    return _request_raw_json(
        "POST",
        url,
        raw_data=raw_data,
        content_type=content_type,
        headers=headers,
        timeout=timeout,
        retry_statuses=(429,),
        sleep_fn=sleep_fn,
    )


def get_json(url, headers=None, timeout=DISCOVERY_TIMEOUT_SECONDS, sleep_fn=None):
    """Perform an HTTPS GET request without redirects and decode a bounded JSON response."""
    return _request_json(
        "GET",
        url,
        headers=headers,
        timeout=timeout,
        retry_statuses=(429, 502, 503, 504),
        sleep_fn=sleep_fn,
    )


def post_json(url, body, headers=None, timeout=GENERATE_TIMEOUT_SECONDS, sleep_fn=None):
    """Perform an HTTPS POST request without redirects, retrying only unbilled HTTP 429."""
    return _request_json(
        "POST",
        url,
        body=body,
        headers=headers,
        timeout=timeout,
        retry_statuses=(429,),
        sleep_fn=sleep_fn,
    )


def download_image(url, timeout=GENERATE_TIMEOUT_SECONDS, resolver=None):
    """Download bounded image bytes from a DNS-pinned public HTTPS URL."""
    _init_http_handlers()
    g = globals()
    http_client = g["_http_client"]
    urllib_mod = g["urllib"]
    urllib_error = g["_urllib_error"]

    parsed, ips = _resolve_public_https_ips(url, resolver=resolver)
    host = (parsed.hostname or "").lower()
    ip_map = {host: ips[0]}
    opener = urllib_mod.request.build_opener(
        g["_SafeImageRedirectHandler"](resolver=resolver, ip_map=ip_map),
        g["_PinnedHTTPSHandler"](ip_map),
    )
    try:
        with opener.open(url, timeout=timeout) as response:
            return _read_bounded(response, MAX_IMAGE_BYTES, "Downloaded image")
    except UserError:
        raise
    except urllib_error.HTTPError as error:
        raise UserError(f"Could not download image from {parsed.hostname} ({error.code}).") from None
    except urllib_error.URLError as error:
        raise UserError(
            f"Could not download image from {parsed.hostname}: {_redact_secrets(error.reason)}"
        ) from None
    except (TimeoutError, http_client.HTTPException, OSError) as error:
        raise UserError(
            f"Could not download image from {parsed.hostname}: {_redact_secrets(error)}"
        ) from None
