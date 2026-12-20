"""SVG extraction, XML allowlist sanitization, format detection, and verification."""

import re
import xml.etree.ElementTree as ET

from .constants import (
    BLOCKED_SVG_TAGS,
    CSS_ESCAPE_RE,
    MAGIC_NUMBERS,
    MEDIA_TYPE_EXTENSIONS,
    PRESENTATION_URL_ATTRS,
    SAFE_DATA_IMAGE_RE,
    SAFE_FRAGMENT_RE,
    SVG_INNERMOST_RE,
    SVG_LOCAL_URL_RE,
    UNSAFE_CSS_RE,
    URI_ATTRS,
    UserError,
)


def _extract_svg_from_text(text):
    for fenced in re.findall(r"```[^\n]*\n(.*?)```", text, re.DOTALL):
        match = SVG_INNERMOST_RE.search(fenced)
        if match:
            return match.group(0)
    match = SVG_INNERMOST_RE.search(text)
    return match.group(0) if match else None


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
    no_comments = re.sub(r"/\*.*?\*/", "", value, flags=re.DOTALL)
    decoded = CSS_ESCAPE_RE.sub(_decode_css_escape, no_comments)
    no_ctrl = re.sub(r"[\x00-\x1f\x7f]+", "", decoded)
    return no_ctrl.replace("\\", "")


def sanitize_svg(data):
    """Strip scripts, event handlers, foreignObject, CSS/external URLs, and unsafe URIs from SVG."""
    try:
        text = data.decode("utf-8").lstrip("\ufeff")
    except UnicodeDecodeError:
        raise UserError("Returned SVG is not valid UTF-8.") from None

    if re.search(r"<!\s*(doctype|entity)\b", text, re.IGNORECASE):
        raise UserError("Refusing SVG containing DOCTYPE or ENTITY declarations.")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise UserError(f"Returned SVG is malformed XML: {err}") from None

    if _local_xml_name(root.tag) != "svg":
        raise UserError("Returned XML root element is not <svg>.")

    def _clean_element(elem):
        for child in list(elem):
            if _local_xml_name(child.tag) in BLOCKED_SVG_TAGS:
                elem.remove(child)
            else:
                _clean_element(child)

        for attr in list(elem.attrib):
            local_attr = _local_xml_name(attr)
            raw_val = elem.attrib[attr]
            if local_attr.startswith("on"):
                del elem.attrib[attr]
                continue
            if local_attr == "style":
                norm_css = _normalize_css_value(raw_val)
                if UNSAFE_CSS_RE.search(norm_css):
                    del elem.attrib[attr]
                continue
            if local_attr in PRESENTATION_URL_ATTRS:
                norm_css = _normalize_css_value(raw_val).strip()
                if "url(" in norm_css.lower() and not SVG_LOCAL_URL_RE.fullmatch(norm_css):
                    del elem.attrib[attr]
                continue
            if local_attr in URI_ATTRS:
                cleaned_val = re.sub(r"[\x00-\x20]+", "", raw_val)
                if not (
                    SAFE_FRAGMENT_RE.fullmatch(cleaned_val)
                    or SAFE_DATA_IMAGE_RE.fullmatch(cleaned_val)
                ):
                    del elem.attrib[attr]

    _clean_element(root)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    return ET.tostring(root, encoding="utf-8")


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
