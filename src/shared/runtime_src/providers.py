"""Provider request builders, response extraction, OpenRouter discovery, and fetch pipeline."""

import sys
from typing import Any

from .briefs import _clean_cell, _clean_md_cell
from .constants import (
    B64_WS_BYTES,
    DISCOVERY_TIMEOUT_SECONDS,
    MAX_RIVERFLOW_REF_BYTES,
    MODEL_SLUG_RE,
    PRICING_NUM_RE,
    QUALITY_MAP_API,
    QUALITY_MAP_OPENAI,
    UserError,
)
from .http_client import download_image, get_json, post_json, post_multipart
from .models import (
    _env_str,
    _model_timeout_seconds,
    _provider_url,
    format_to_mode,
    get_models_config,
    normalize_mode,
    size_to_aspect,
    validate_refs_for_model,
)
from .svg import _extract_svg_from_text, detect_format, sanitize_svg, verify_requested_format


def call_provider(
    provider,
    model,
    prompt,
    size,
    output_format,
    env,
    models_config=None,
    quality="high",
    ref_images=None,
):
    """Call the selected provider endpoint with header-only authentication."""
    cfg = models_config or get_models_config()
    if quality not in QUALITY_MAP_OPENAI:
        choices = ", ".join(QUALITY_MAP_OPENAI)
        raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')
    mode = format_to_mode(output_format)
    timeout = _model_timeout_seconds(cfg, mode, provider, model)
    refs: list[dict[str, Any]] = list(ref_images or [])
    if refs:
        validate_refs_for_model(len(refs), model, cfg)
        if (
            model == "sourceful/riverflow-v2.6-pro"
            and sum(len(r["data"]) for r in refs) > MAX_RIVERFLOW_REF_BYTES
        ):
            raise UserError(
                f'Total reference image size exceeds Riverflow body cap ({MAX_RIVERFLOW_REF_BYTES} bytes).'
            )

    if provider == "openai":
        api_key = _env_str(env, cfg["providers"]["openai"]["env"])
        if not api_key:
            raise UserError("OPENAI_API_KEY is not set.")
        if refs:
            edits_endpoint = cfg["providers"]["openai"].get(
                "edits_url_template", "https://api.openai.com/v1/images/edits"
            )
            fields = [
                ("model", model),
                ("prompt", prompt),
                ("size", size),
                ("quality", QUALITY_MAP_OPENAI[quality]),
                ("output_format", output_format),
            ]
            field_name = "image[]" if len(refs) > 1 else "image"
            files = [(field_name, r["filename"], r["mime_type"], r["data"]) for r in refs]
            return post_multipart(
                edits_endpoint,
                fields,
                files,
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=timeout,
            )
        endpoint = _provider_url(cfg, "openai")
        return post_json(
            endpoint,
            {
                "model": model,
                "prompt": prompt,
                "size": size,
                "quality": QUALITY_MAP_OPENAI[quality],
                "output_format": output_format,
            },
            {"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )

    if provider == "gemini":
        api_key = _env_str(env, cfg["providers"]["gemini"]["env"])
        if not api_key:
            raise UserError("GEMINI_API_KEY is not set.")
        if quality != "high":
            print(
                f"Note: Gemini does not support --quality; ignoring --quality {quality}.",
                file=sys.stderr,
            )
        endpoint = _provider_url(cfg, "gemini", model=model)
        format_note = (
            " Output valid standalone SVG XML (<svg ...>...</svg>)."
            if output_format == "svg"
            else ""
        )
        parts: list[dict[str, Any]] = [
            {
                "text": (
                    f"{prompt}\n\nRender at approximately {size} pixels."
                    f"{format_note}"
                )
            }
        ]
        if refs:
            import base64

            for ref in refs:
                parts.append(
                    {
                        "inlineData": {
                            "mimeType": ref["mime_type"],
                            "data": base64.b64encode(ref["data"]).decode("ascii"),
                        }
                    }
                )
        return post_json(
            endpoint,
            {
                "contents": [{"parts": parts}],
                "generationConfig": {
                    "responseModalities": ["TEXT", "IMAGE"],
                    "imageConfig": {"aspectRatio": size_to_aspect(size)},
                },
            },
            headers={"x-goog-api-key": api_key},
            timeout=timeout,
        )

    if provider == "openrouter":
        api_key = _env_str(env, cfg["providers"]["openrouter"]["env"])
        if not api_key:
            raise UserError("OPENROUTER_API_KEY is not set.")
        endpoint = _provider_url(cfg, "openrouter")
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "aspect_ratio": size_to_aspect(size),
            "size": size,
            "output_format": output_format,
        }
        if refs:
            import base64

            payload["input_references"] = [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": (
                            f"data:{ref['mime_type']};base64,"
                            f"{base64.b64encode(ref['data']).decode('ascii')}"
                        )
                    },
                }
                for ref in refs
            ]
        catalog = cfg.get("catalog")
        meta = catalog.get(model) if isinstance(catalog, dict) else None
        tiers = meta.get("quality_tiers") if isinstance(meta, dict) else None
        if isinstance(tiers, list):
            if not tiers:
                if quality != "high":
                    print(
                        f'Note: "{model}" does not support --quality; ignoring --quality {quality}.',
                        file=sys.stderr,
                    )
            elif quality in tiers:
                payload["quality"] = QUALITY_MAP_API[quality]
            else:
                payload["quality"] = "high"
                print(
                    f'Note: "{model}" supports low/high quality only; mapping --quality {quality} to "high".',
                    file=sys.stderr,
                )
        else:
            payload["quality"] = QUALITY_MAP_API[quality]
        return post_json(
            endpoint,
            payload,
            {"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )

    choices = ", ".join(cfg["providers_order"])
    raise UserError(f'Unknown provider "{provider}". Choose one of: {choices}.')


def extract_image(provider, body, output_format="png"):
    """Extract base64, raw bytes, or HTTPS download URL from provider response JSON."""
    if not isinstance(body, dict):
        return None
    if provider == "gemini":
        candidates = body.get("candidates")
        first_candidate = (
            candidates[0] if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict) else {}
        )
        content = first_candidate.get("content")
        raw_parts = content.get("parts") if isinstance(content, dict) else None
        parts: list[Any] = raw_parts if isinstance(raw_parts, list) else []
        if output_format == "svg":
            svg_inline = next(
                (
                    p
                    for p in parts
                    if isinstance(p, dict)
                    and isinstance(p.get("inlineData"), dict)
                    and p["inlineData"].get("data")
                    and str(p["inlineData"].get("mimeType") or "").lower().startswith("image/svg+xml")
                ),
                None,
            )
            if svg_inline:
                inline = svg_inline["inlineData"]
                return {"b64": inline["data"], "mediaType": inline.get("mimeType")}
            for item in parts:
                text = item.get("text") if isinstance(item, dict) else None
                if isinstance(text, str):
                    svg = _extract_svg_from_text(text)
                    if svg:
                        return {"bytes": svg.encode("utf-8"), "mediaType": "image/svg+xml"}
        part = next(
            (
                p
                for p in parts
                if isinstance(p, dict)
                and isinstance(p.get("inlineData"), dict)
                and p["inlineData"].get("data")
            ),
            None,
        )
        if part:
            inline = part["inlineData"]
            return {"b64": inline["data"], "mediaType": inline.get("mimeType")}
        prompt_feedback = body.get("promptFeedback")
        block_reason = prompt_feedback.get("blockReason") if isinstance(prompt_feedback, dict) else None
        finish_reason = first_candidate.get("finishReason")
        if block_reason:
            raise UserError(f"Gemini blocked generation ({block_reason}).")
        if finish_reason == "STOP":
            raise UserError("Gemini finished without returning image data (finishReason=STOP).")
        if finish_reason:
            raise UserError(f"Gemini stopped generation ({finish_reason}).")
        return None

    data = body.get("data")
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        return None
    first = data[0]
    media_type = first.get("media_type")
    if first.get("b64_json"):
        return {"b64": first["b64_json"], "mediaType": media_type}
    if first.get("url"):
        return {"url": first["url"], "mediaType": media_type}
    return None


def _format_release_date(created):
    if isinstance(created, (int, float)) and created > 0:
        from datetime import datetime, timezone

        try:
            return datetime.fromtimestamp(created, tz=timezone.utc).strftime("%Y-%m-%d")
        except (OverflowError, OSError, ValueError):
            return "unknown"
    return "unknown"


def _valid_price_number(value):
    if value is None or value == "":
        return None
    text = str(value).strip()
    if PRICING_NUM_RE.fullmatch(text):
        return text
    return None


def _is_zero_price(text):
    try:
        return float(text) == 0.0
    except ValueError:
        return False


def _format_pricing(pricing):
    if not isinstance(pricing, dict) or not pricing:
        return "unlisted"
    saw_numeric = False
    parts = []
    img_cost = _valid_price_number(pricing.get("image"))
    if img_cost is not None:
        saw_numeric = True
        if not _is_zero_price(img_cost):
            parts.append(f"${img_cost}/image")
    mp_cost = _valid_price_number(pricing.get("megapixel"))
    if mp_cost is not None:
        saw_numeric = True
        if not _is_zero_price(mp_cost):
            parts.append(f"${mp_cost}/MP")
    img_tok = _valid_price_number(pricing.get("image_output")) or _valid_price_number(
        pricing.get("image_token")
    )
    if img_tok is not None:
        saw_numeric = True
        if not _is_zero_price(img_tok):
            parts.append(f"${float(img_tok) * 1_000_000:.2f}/1M img-tok")
    p_cost = _valid_price_number(pricing.get("prompt"))
    c_cost = _valid_price_number(pricing.get("completion"))
    if p_cost is not None or c_cost is not None:
        saw_numeric = True
        if (p_cost is not None and not _is_zero_price(p_cost)) or (
            c_cost is not None and not _is_zero_price(c_cost)
        ):
            parts.append(f"in:{p_cost or '?'} out:{c_cost or '?'}/tok")
    if parts:
        return _clean_md_cell(", ".join(dict.fromkeys(parts)))
    return "free" if saw_numeric else "unlisted"


def format_openrouter_models(items):
    """Validate and sanitize OpenRouter model entries before displaying to agent harness context."""
    rows = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        model_id = item.get("id")
        if (
            not isinstance(model_id, str)
            or "/" not in model_id
            or ".." in model_id
            or not MODEL_SLUG_RE.fullmatch(model_id)
        ):
            continue
        provider = _clean_cell(model_id.split("/", 1)[0])
        rows.append(
            {
                "id": model_id,
                "provider": provider,
                "release_date": _format_release_date(item.get("created")),
                "pricing": _format_pricing(item.get("pricing")),
            }
        )
    rows.sort(key=lambda r: (r["release_date"], r["id"]), reverse=True)
    return rows


def discover_openrouter_models(env, mode="standard", models_config=None):
    """Fetch currently available OpenRouter image models for standard image generation."""
    mode = normalize_mode(mode)
    if mode != "standard":
        raise UserError(
            "OpenRouter dynamic discovery is disabled for SVG generation. "
            f"Use one of the curated {mode} models."
        )
    cfg = models_config or get_models_config()
    endpoints = cfg["providers"]["openrouter"]["discovery_endpoints"]
    headers = {}
    api_key = _env_str(env, "OPENROUTER_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    last_error = None
    for url in endpoints:
        try:
            payload = get_json(url, headers=headers, timeout=DISCOVERY_TIMEOUT_SECONDS)
            items = payload.get("data") if isinstance(payload, dict) else payload
            if isinstance(items, list) and items:
                rows = format_openrouter_models(items)
                if rows:
                    return rows
        except UserError as err:
            last_error = err
            continue
    if last_error is not None:
        raise last_error
    return []


def _normalize_model_id(name):
    return name.strip().lower().split("/", 1)[-1]


def _warn_if_model_mismatch(provider, requested_model, body):
    """Emit a non-blocking stderr warning when a provider reports a different model."""
    if not isinstance(body, dict):
        return
    returned = body.get("model")
    if not returned and provider == "gemini":
        returned = body.get("modelVersion")
        if not returned:
            candidates = body.get("candidates")
            if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict):
                returned = candidates[0].get("modelVersion")
    if not isinstance(returned, str) or not returned.strip():
        return
    req_norm = _normalize_model_id(requested_model)
    ret_norm = _normalize_model_id(returned)
    if (
        ret_norm == req_norm
        or ret_norm.startswith(req_norm + "-")
        or ret_norm.startswith(req_norm + ":")
    ):
        return
    print(
        f'Warning: requested model "{requested_model}" on {provider}, '
        f'but response reported "{returned.strip()}".',
        file=sys.stderr,
    )


def _decode_strict_base64(raw_b64):
    """Strictly decode a base64 string, stripping whitespace while rejecting invalid chars."""
    import binascii

    if not isinstance(raw_b64, str):
        raise UserError("Provider returned invalid base64 image data.")
    if sys.version_info >= (3, 11):
        try:
            return binascii.a2b_base64(raw_b64, strict_mode=True)
        except (binascii.Error, ValueError):
            pass
    try:
        stripped = raw_b64.encode("ascii").translate(None, B64_WS_BYTES)
    except UnicodeEncodeError:
        try:
            stripped = "".join(raw_b64.split()).encode("ascii")
        except UnicodeEncodeError as err:
            raise UserError(f"Provider returned invalid base64 image data: {err}") from None
    try:
        if sys.version_info >= (3, 11):
            return binascii.a2b_base64(stripped, strict_mode=True)
        import base64

        return base64.b64decode(stripped, validate=True)
    except (binascii.Error, ValueError) as err:
        raise UserError(f"Provider returned invalid base64 image data: {err}") from None


def _fetch_and_prepare_image(
    provider, model, prompt, size, output_format, env, cfg, quality="high", ref_images=None
):
    """Call provider, extract and decode/download bytes, verify format, and sanitize SVG."""
    body = call_provider(
        provider,
        model,
        prompt,
        size,
        output_format,
        env,
        cfg,
        quality=quality,
        ref_images=ref_images,
    )
    _warn_if_model_mismatch(provider, model, body)
    image = extract_image(provider, body, output_format=output_format)
    if not image:
        keys = ", ".join((body or {}).keys()) or "(none)"
        raise UserError(f"{provider} returned no image data. Response keys: {keys}")

    if image.get("bytes") is not None:
        data = image["bytes"]
    elif image.get("b64"):
        data = _decode_strict_base64(image["b64"])
    else:
        data = download_image(image["url"])

    ext = detect_format(data, image.get("mediaType"))
    verify_requested_format(output_format, ext)
    if ext == "svg":
        data = sanitize_svg(data)
    return data, ext
