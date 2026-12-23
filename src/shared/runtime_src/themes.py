"""WCAG contrast math, theme presets, profile parsing, and accessible SVG re-theming."""

from .briefs import _clean_yaml_scalar
from .constants import (
    CSS_VAR_CALL_RE,
    CSS_VAR_DEF_RE,
    HEX_COLOR_RE,
    ID_PREFIX_RE,
    PRESENTATION_URL_ATTRS,
    SVG_DOCTYPE_RE,
    THEME_PRESETS,
    THEME_TOKENS,
    URI_ATTRS,
    URL_HASH_REF_RE,
    UserError,
)
from .http_client import _redact_secrets
from .svg import _local_xml_name, _sanitize_svg_root, _serialize_svg_root


def get_theme_presets():
    """Return baked THEME_PRESETS or load src/shared/themes/presets.json in dev mode."""
    if THEME_PRESETS is not None:
        return THEME_PRESETS
    import json
    from pathlib import Path

    here = Path(__file__).resolve().parent
    presets_path = here / "themes" / "presets.json"
    if not presets_path.is_file():
        presets_path = here.parent / "themes" / "presets.json"
    try:
        return json.loads(presets_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise UserError(f"Could not load theme presets {presets_path.name}: {err}") from None


def _parse_hex_color(raw):
    """Validate #RGB or #RRGGBB hex color and normalize to uppercase #RRGGBB."""
    if not isinstance(raw, str):
        raise UserError(f'Invalid hex color "{raw}". Expected #RGB or #RRGGBB.')
    val = raw.strip()
    if not HEX_COLOR_RE.fullmatch(val):
        raise UserError(f'Invalid hex color "{raw}". Expected #RGB or #RRGGBB.')
    if len(val) == 4:
        return "#" + "".join(ch * 2 for ch in val[1:]).upper()
    return val.upper()


def _hex_to_rgb(hex_color):
    norm = _parse_hex_color(hex_color)
    return int(norm[1:3], 16), int(norm[3:5], 16), int(norm[5:7], 16)


def _rgb_to_hex(r, g, b):
    return f"#{max(0, min(255, round(r))):02X}{max(0, min(255, round(g))):02X}{max(0, min(255, round(b))):02X}"


def _relative_luminance(hex_color):
    r, g, b = _hex_to_rgb(hex_color)

    def _chan(c):
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b)


def contrast_ratio(hex1, hex2):
    """Compute WCAG 2.1 contrast ratio between two hex colors."""
    l1 = _relative_luminance(hex1)
    l2 = _relative_luminance(hex2)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def _hls_to_hex(h, lightness, s):
    import colorsys

    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, lightness)), max(0.0, min(1.0, s)))
    return _rgb_to_hex(r * 255.0, g * 255.0, b * 255.0)


def derive_theme_from_color(primary_hex, mode="light"):
    """Derive a 7-token palette from one primary hex color with WCAG >=7:1 body text contrast."""
    import colorsys

    if mode not in ("light", "dark"):
        raise UserError(f'Unknown theme mode "{mode}". Choose "light" or "dark".')
    norm = _parse_hex_color(primary_hex)
    r, g, b = _hex_to_rgb(norm)
    h, lightness, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    tint_s = min(s, 0.22)
    accent_s = max(0.35, min(s, 0.85)) if s >= 0.08 else s

    if mode == "light":
        bg = _hls_to_hex(h, 0.975, tint_s)
        surface = "#FFFFFF"
        text = _hls_to_hex(h, 0.10, min(tint_s, 0.25))
        muted = _hls_to_hex(h, 0.31, min(tint_s, 0.20))
        border = _hls_to_hex(h, 0.82, min(tint_s, 0.18))
        if contrast_ratio(text, bg) < 7.0 or contrast_ratio(text, surface) < 7.0:
            text = "#0F172A"
        accent = norm
        acc_l = lightness
        while contrast_ratio(accent, bg) < 4.5 and acc_l > 0.08:
            acc_l = max(0.08, acc_l - 0.04)
            accent = _hls_to_hex(h, acc_l, accent_s)
        if contrast_ratio(accent, bg) < 4.5:
            accent = text
        acc2_l = min(acc_l, 0.38)
        accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.72))
        while contrast_ratio(accent2, bg) < 4.5 and acc2_l > 0.08:
            acc2_l = max(0.08, acc2_l - 0.04)
            accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.72))
        if contrast_ratio(accent2, bg) < 4.5:
            accent2 = text
    else:
        bg = _hls_to_hex(h, 0.10, min(tint_s, 0.28))
        surface = _hls_to_hex(h, 0.16, min(tint_s, 0.26))
        text = _hls_to_hex(h, 0.96, min(tint_s, 0.15))
        muted = _hls_to_hex(h, 0.79, min(tint_s, 0.18))
        border = _hls_to_hex(h, 0.29, min(tint_s, 0.22))
        if contrast_ratio(text, bg) < 7.0 or contrast_ratio(text, surface) < 7.0:
            text = "#F8FAFC"
        accent = norm
        acc_l = lightness
        while contrast_ratio(accent, bg) < 4.5 and acc_l < 0.92:
            acc_l = min(0.92, acc_l + 0.04)
            accent = _hls_to_hex(h, acc_l, accent_s)
        if contrast_ratio(accent, bg) < 4.5:
            accent = text
        acc2_l = max(acc_l, 0.65)
        accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.75))
        while contrast_ratio(accent2, bg) < 4.5 and acc2_l < 0.92:
            acc2_l = min(0.92, acc2_l + 0.04)
            accent2 = _hls_to_hex(h + 0.08, acc2_l, min(accent_s, 0.75))
        if contrast_ratio(accent2, bg) < 4.5:
            accent2 = text

    return {
        "bg": bg,
        "surface": surface,
        "text": text,
        "muted": muted,
        "accent": accent,
        "accent2": accent2,
        "border": border,
    }


def parse_theme_profile(text):
    """Parse a strict JSON or Markdown key: #HEX theme profile with zero unsafe CSS/URLs."""
    if not isinstance(text, str) or not text.strip():
        raise UserError("Theme profile is empty.")
    stripped = text.strip()
    palette: dict[str, str] = {}
    if stripped.startswith("{"):
        import json

        try:
            loaded = json.loads(stripped)
        except json.JSONDecodeError as err:
            raise UserError(f"Theme profile JSON is invalid: {err}") from None
        if not isinstance(loaded, dict):
            raise UserError("Theme profile JSON must be an object mapping token names to hex colors.")
        for key, val in loaded.items():
            clean_key = str(key).strip().lower().removeprefix("--vk-")
            if clean_key not in THEME_TOKENS:
                raise UserError(
                    f'Unknown theme token "{key}". Allowed tokens: {", ".join(THEME_TOKENS)}.'
                )
            palette[clean_key] = _parse_hex_color(val)
    else:
        for line in stripped.splitlines():
            clean_line = line.strip().lstrip("-* ").strip()
            if not clean_line or clean_line.startswith("#") or clean_line.startswith("<!--"):
                continue
            if ":" not in clean_line:
                continue
            key_raw, val_raw = clean_line.split(":", 1)
            clean_key = key_raw.strip().strip("`").lower().removeprefix("--vk-")
            if clean_key not in THEME_TOKENS:
                continue
            clean_val = val_raw.strip().strip("`\"'")
            palette[clean_key] = _parse_hex_color(clean_val)

    if not palette:
        raise UserError(
            f"Theme profile contained no valid token entries. Allowed tokens: {', '.join(THEME_TOKENS)}."
        )
    return palette


def _prefix_svg_ids(root, id_prefix):
    """Prefix all element IDs and update matching #id and url(#id) references inside SVG XML."""
    if not ID_PREFIX_RE.fullmatch(id_prefix):
        raise UserError(
            f'Invalid --id-prefix "{id_prefix}". Start with a letter and use only letters, digits, _ or - (max 32 chars).'
        )
    prefix_dash = f"{id_prefix}-"
    id_map: dict[str, str] = {}
    for elem in root.iter():
        old_id = elem.attrib.get("id")
        if old_id and not old_id.startswith(prefix_dash):
            new_id = f"{prefix_dash}{old_id}"
            id_map[old_id] = new_id
            elem.attrib["id"] = new_id

    if not id_map:
        return

    def _replace_url_ref(match):
        old_ref = match.group(1)
        new_ref = id_map.get(old_ref, old_ref)
        return f"url(#{new_ref})"

    uri_attrs = URI_ATTRS
    pres_attrs = PRESENTATION_URL_ATTRS
    url_hash_re = URL_HASH_REF_RE
    for elem in root.iter():
        attrib = elem.attrib
        if not attrib:
            continue
        for attr, val in attrib.items():
            if not val:
                continue
            local_attr = (
                attr.rsplit("}", 1)[-1].lower()
                if "}" in attr
                else (attr if attr.islower() else attr.lower())
            )
            if local_attr in uri_attrs and val[0] == "#":
                old_ref = val[1:]
                new_ref = id_map.get(old_ref)
                if new_ref is not None:
                    attrib[attr] = f"#{new_ref}"
            elif local_attr in pres_attrs and "url(#" in val:
                attrib[attr] = url_hash_re.sub(_replace_url_ref, val)


def ensure_accessible_svg(root, title=None, id_prefix=None):
    """Set role='img', ensure <title> when provided, and optionally prefix internal IDs."""
    root.attrib["role"] = "img"
    if title is not None:
        clean_title = _clean_yaml_scalar(_redact_secrets(title))
        if clean_title:
            existing_title = next(
                (child for child in list(root) if _local_xml_name(child.tag) == "title"),
                None,
            )
            if existing_title is not None:
                existing_title.text = clean_title
            else:
                import xml.etree.ElementTree as ET

                tag_prefix = ""
                if root.tag.startswith("{") and "}" in root.tag:
                    tag_prefix = root.tag[: root.tag.index("}") + 1]
                title_elem = ET.Element(f"{tag_prefix}title")
                title_elem.text = clean_title
                root.insert(0, title_elem)
    if id_prefix is not None:
        _prefix_svg_ids(root, id_prefix)


def _extract_existing_vk_tokens(root):
    """Collect any existing --vk-* hex values from inline svg style or <style> :root blocks."""
    existing: dict[str, str] = {}
    root_style = root.attrib.get("style", "")
    for var_name, hex_val in CSS_VAR_DEF_RE.findall(root_style):
        existing[var_name.removeprefix("--vk-").lower()] = _parse_hex_color(hex_val)
    for elem in root.iter():
        if _local_xml_name(elem.tag) == "style" and elem.text:
            for var_name, hex_val in CSS_VAR_DEF_RE.findall(elem.text):
                role = var_name.removeprefix("--vk-").lower()
                existing.setdefault(role, _parse_hex_color(hex_val))
    return existing


def _merge_style_css_vars(existing_style, palette):
    """Replace or append safe --vk-* CSS custom properties on an inline style attribute."""
    kept: list[str] = []
    for part in existing_style.split(";"):
        piece = part.strip()
        if not piece or ":" not in piece:
            continue
        prop = piece.split(":", 1)[0].strip().lower()
        if prop.startswith("--vk-"):
            continue
        kept.append(piece)
    for role in THEME_TOKENS:
        if role in palette:
            kept.append(f"--vk-{role}:{palette[role]}")
    return ";".join(kept)


def retheme_svg(data, palette, title=None, id_prefix=None):
    """Retheme standalone SVG using safe inline --vk-* vars, accessible tags, and sanitize_svg."""
    if not isinstance(palette, dict) or not palette:
        raise UserError("Retheme palette must be a non-empty mapping of token names to hex colors.")
    normalized_palette: dict[str, str] = {}
    for key, val in palette.items():
        clean_key = str(key).strip().lower().removeprefix("--vk-")
        if clean_key not in THEME_TOKENS:
            raise UserError(
                f'Unknown theme token "{key}". Allowed tokens: {", ".join(THEME_TOKENS)}.'
            )
        normalized_palette[clean_key] = _parse_hex_color(val)

    try:
        text = data.decode("utf-8").lstrip("\ufeff")
    except UnicodeDecodeError:
        raise UserError("Input SVG is not valid UTF-8.") from None

    if "<!" in text and SVG_DOCTYPE_RE.search(text):
        raise UserError("Refusing SVG containing DOCTYPE or ENTITY declarations.")

    import xml.etree.ElementTree as ET

    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise UserError(f"Input SVG is malformed XML: {err}") from None

    if _local_xml_name(root.tag) != "svg":
        raise UserError("Input XML root element is not <svg>.")

    old_tokens = _extract_existing_vk_tokens(root)
    old_hex_to_role: dict[str, str] = {}
    for role, old_hex in old_tokens.items():
        if role in normalized_palette:
            old_hex_to_role.setdefault(old_hex, role)

    root.attrib["style"] = _merge_style_css_vars(root.attrib.get("style", ""), normalized_palette)

    def _replace_var_fallback(match):
        var_name = match.group(1)
        role = var_name.removeprefix("--vk-").lower()
        new_hex = normalized_palette.get(role)
        if new_hex:
            return f"var({var_name}, {new_hex})"
        return match.group(0)

    hex_re = HEX_COLOR_RE
    var_call_re = CSS_VAR_CALL_RE
    for elem in root.iter():
        attrib = elem.attrib
        if not attrib:
            continue
        role_attr = attrib.get("data-vk-role", "").strip().lower()
        for attr in ("fill", "stroke"):
            raw_val = attrib.get(attr)
            if raw_val is None:
                continue
            val = raw_val.strip()
            if "var(--vk-" in val.lower():
                attrib[attr] = var_call_re.sub(_replace_var_fallback, val)
                continue
            if role_attr in normalized_palette and val.lower() != "none":
                attrib[attr] = normalized_palette[role_attr]
                continue
            if val.startswith("#") and hex_re.fullmatch(val):
                norm_val = "#" + "".join(ch * 2 for ch in val[1:]).upper() if len(val) == 4 else val.upper()
                mapped_role = old_hex_to_role.get(norm_val)
                if mapped_role and mapped_role in normalized_palette:
                    attrib[attr] = normalized_palette[mapped_role]

    ensure_accessible_svg(root, title=title, id_prefix=id_prefix)
    _sanitize_svg_root(root)
    return _serialize_svg_root(root)
