"""SVG extraction, XML allowlist sanitization, format detection, and verification."""

from typing import Any

from .constants import (
    BLOCKED_SVG_TAGS,
    CSS_COMMENT_RE,
    CSS_ESCAPE_RE,
    CSS_STRIP_TABLE,
    MAGIC_NUMBERS,
    MEDIA_TYPE_EXTENSIONS,
    PRESENTATION_URL_ATTRS,
    SAFE_DATA_IMAGE_RE,
    SAFE_FRAGMENT_RE,
    SVG_DOCTYPE_RE,
    SVG_LOCAL_URL_RE,
    UNSAFE_CSS_RE,
    URI_ATTRS,
    URI_WS_TABLE,
    UserError,
)


def _find_innermost_svg(text):
    low = text.lower()
    search_from = 0
    while True:
        end_idx = low.find("</svg>", search_from)
        if end_idx == -1:
            return None
        open_idx = low.rfind("<svg", search_from, end_idx)
        while open_idx != -1:
            after = open_idx + 4
            if after < end_idx and not (low[after].isalnum() or low[after] == "_"):
                if low.find(">", after, end_idx) != -1:
                    return text[open_idx : end_idx + 6]
                break
            open_idx = low.rfind("<svg", search_from, open_idx)
        search_from = end_idx + 6


def _extract_svg_from_text(text):
    if "```" in text:
        pos = 0
        while True:
            start = text.find("```", pos)
            if start == -1:
                break
            nl = text.find("\n", start + 3)
            if nl == -1:
                break
            end = text.find("```", nl + 1)
            if end == -1:
                break
            svg = _find_innermost_svg(text[nl + 1 : end])
            if svg is not None:
                return svg
            pos = end + 3
    return _find_innermost_svg(text)


def _local_xml_name(tag_or_attr):
    return tag_or_attr.rsplit("}", 1)[-1].lower()


def _decode_css_escape(match):
    hex_digits = match.group(1)
    if hex_digits is not None:
        code_point = int(hex_digits, 16)
        if code_point == 0 or 0xD800 <= code_point <= 0xDFFF or code_point > 0x10FFFF:
            return "\ufffd"
        return chr(code_point)
    return match.group(2)


def _normalize_css_value(value):
    """Strip CSS comments, decode CSS Syntax Level 3 escapes, and remove control characters."""
    if "/*" in value:
        value = CSS_COMMENT_RE.sub("", value)
    if "\\" in value:
        value = CSS_ESCAPE_RE.sub(_decode_css_escape, value)
    return value.translate(CSS_STRIP_TABLE)


def _sanitize_svg_root(root):
    """Mutate an ElementTree <svg> root in place to strip unsafe elements and attributes."""
    blocked = BLOCKED_SVG_TAGS
    pres_attrs = PRESENTATION_URL_ATTRS
    uri_attrs = URI_ATTRS
    unsafe_css = UNSAFE_CSS_RE
    local_url = SVG_LOCAL_URL_RE
    safe_frag = SAFE_FRAGMENT_RE
    safe_data = SAFE_DATA_IMAGE_RE
    uri_ws_table = URI_WS_TABLE

    stack = [root]
    while stack:
        elem = stack.pop()
        if len(elem):
            to_remove: list[Any] | None = None
            for child in elem:
                tag = child.tag
                local_tag = tag.rsplit("}", 1)[-1].lower() if "}" in tag else (tag if tag.islower() else tag.lower())
                if local_tag in blocked:
                    if to_remove is None:
                        to_remove = [child]
                    else:
                        to_remove.append(child)
                else:
                    stack.append(child)
            if to_remove is not None:
                for child in to_remove:
                    elem.remove(child)

        attrib = elem.attrib
        if attrib:
            bad_attrs: list[str] | None = None
            for attr, raw_val in attrib.items():
                local_attr = (
                    attr.rsplit("}", 1)[-1].lower()
                    if "}" in attr
                    else (attr if attr.islower() else attr.lower())
                )
                if local_attr.startswith("on"):
                    pass
                elif local_attr == "style":
                    if not unsafe_css.search(_normalize_css_value(raw_val)):
                        continue
                elif local_attr in pres_attrs:
                    if "(" not in raw_val and "\\" not in raw_val:
                        continue
                    norm_css = _normalize_css_value(raw_val).strip()
                    if not ("url(" in norm_css.lower() and not local_url.fullmatch(norm_css)):
                        continue
                elif local_attr in uri_attrs:
                    cleaned_val = raw_val.translate(uri_ws_table)
                    if safe_frag.fullmatch(cleaned_val) or safe_data.fullmatch(cleaned_val):
                        continue
                else:
                    continue
                if bad_attrs is None:
                    bad_attrs = [attr]
                else:
                    bad_attrs.append(attr)
            if bad_attrs is not None:
                for attr in bad_attrs:
                    del attrib[attr]


def _serialize_svg_root(root):
    import xml.etree.ElementTree as ET

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    return ET.tostring(root, encoding="unicode").encode("utf-8")


def sanitize_svg(data):
    """Strip scripts, event handlers, foreignObject, CSS/external URLs, and unsafe URIs from SVG."""
    import xml.etree.ElementTree as ET

    try:
        text = data.decode("utf-8").lstrip("\ufeff")
    except UnicodeDecodeError:
        raise UserError("Returned SVG is not valid UTF-8.") from None

    if "<!" in text and SVG_DOCTYPE_RE.search(text):
        raise UserError("Refusing SVG containing DOCTYPE or ENTITY declarations.")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise UserError(f"Returned SVG is malformed XML: {err}") from None

    if _local_xml_name(root.tag) != "svg":
        raise UserError("Returned XML root element is not <svg>.")

    _sanitize_svg_root(root)
    return _serialize_svg_root(root)


def _strip_leading_xml_comments(head):
    """Iteratively strip leading whitespace and XML comments from a markup header."""
    pos = 0
    n = len(head)
    while pos < n:
        while pos < n and head[pos] in " \t\r\n\ufeff":
            pos += 1
        if head.startswith("<!--", pos):
            end = head.find("-->", pos + 4)
            if end == -1:
                break
            pos = end + 3
            continue
        break
    return head[pos:]


def detect_format(data, media_type=None):
    """Detect real output format from magic bytes or markup head before falling back to MIME."""
    if data:
        for ext, magic in MAGIC_NUMBERS:
            if data[: len(magic)] == magic:
                return ext
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "webp"
        raw_head = data[:8192].decode("utf-8", errors="ignore")
        head = _strip_leading_xml_comments(raw_head).lower()
        if head.startswith("<svg") or (
            (head.startswith("<?xml") or head.startswith("<!doctype svg")) and "<svg" in head
        ):
            return "svg"
        if head.startswith("<!doctype html") or head.startswith("<html"):
            return "html"
    return MEDIA_TYPE_EXTENSIONS.get(media_type, "png")


def verify_requested_format(requested_format, actual_ext, allow_raster_mismatch=False):
    """Refuse silent extension mismatches and never save SVG/HTML bytes as PNG."""
    if requested_format == "svg" and actual_ext != "svg":
        raise UserError(
            f'Requested SVG output, but the provider returned "{actual_ext}" data instead. '
            "Try recraft/recraft-v4.1-vector on OpenRouter or Auto Mode."
        )
    if requested_format == "png":
        if actual_ext in ("svg", "html"):
            raise UserError(
                f'Requested PNG output, but the provider returned "{actual_ext}" markup instead.'
            )
        if actual_ext != "png" and not allow_raster_mismatch:
            raise UserError(
                f'Requested PNG output, but the provider returned "{actual_ext}" data instead.'
            )
