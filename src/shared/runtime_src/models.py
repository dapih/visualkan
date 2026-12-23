"""Model registry loading, routing, sizing, prompt validation, and status reporting."""

from typing import Any

from .constants import (
    ALL_CAPS_HEADER_RE,
    GENERATE_TIMEOUT_SECONDS,
    MAX_DIMENSION,
    MAX_UNLISTED_REFS,
    MIN_DIMENSION,
    MODE_ENV_VARS,
    MODEL_SLUG_RE,
    MODELS_CONFIG,
    OUTPUT_FORMATS,
    PROMPT_MIN_WORDS,
    QUOTED_STRING_RE,
    STANDARD_ASPECTS,
    TEMPLATE_BRACKET_RE,
    VALID_MODES,
    UserError,
)


def _env_str(env, key):
    """Return a stripped environment variable value, treating whitespace-only values as unset."""
    if not env:
        return ""
    val = env.get(key)
    return val.strip() if isinstance(val, str) else ""


def _get_mode_env(mode, kind, env, warn=True):
    """Read mode env var value and its variable name."""
    del warn
    primary_name = MODE_ENV_VARS[mode][kind]
    return _env_str(env, primary_name), primary_name


def get_models_config():
    """Return baked MODELS_CONFIG or load src/shared/models.json in dev mode."""
    if MODELS_CONFIG is not None:
        return MODELS_CONFIG
    import json
    from pathlib import Path

    here = Path(__file__).resolve().parent
    models_path = here / "models.json"
    if not models_path.is_file():
        models_path = here.parent / "models.json"
    try:
        return json.loads(models_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise UserError(f"Could not load model registry {models_path.name}: {err}") from None


def _provider_url(cfg, provider, model=None):
    """Resolve provider endpoint URL from schema v2 url_template or legacy endpoint fields."""
    prov_cfg = cfg["providers"][provider]
    template = (
        prov_cfg.get("url_template")
        or prov_cfg.get("endpoint_template")
        or prov_cfg.get("endpoint")
    )
    if not isinstance(template, str) or not template:
        raise UserError(f'Provider "{provider}" has no configured endpoint URL.')
    if "{model}" in template:
        safe_model = validate_model_slug(model)
        return template.format(model=safe_model)
    return template


def _mode_models(cfg, mode, provider):
    """Return normalized model entry dicts for mode/provider across v2 catalog and legacy v1 schemas."""
    catalog = cfg.get("catalog") if isinstance(cfg.get("catalog"), dict) else {}
    raw_models = cfg["modes"][mode][provider].get("models", [])
    entries: list[dict[str, Any]] = []
    for item in raw_models:
        if isinstance(item, str):
            meta = catalog.get(item)
            if isinstance(meta, dict):
                entry = {"id": item, **meta}
            else:
                entry = {"id": item, "label": item}
            entries.append(entry)
        elif isinstance(item, dict) and item.get("id"):
            model_id = item["id"]
            meta = catalog.get(model_id)
            if isinstance(meta, dict):
                entry = {**meta, **item}
            else:
                entry = dict(item)
            entries.append(entry)
    return entries


def normalize_mode(mode, warn=True):
    """Validate mode against VALID_MODES."""
    del warn
    if mode not in VALID_MODES:
        choices = ", ".join(VALID_MODES)
        raise UserError(f'Unknown mode "{mode}". Choose one of: {choices}.')
    return mode


def format_to_mode(output_format):
    """Map an output format to its model registry mode."""
    if output_format not in OUTPUT_FORMATS:
        choices = ", ".join(OUTPUT_FORMATS)
        raise UserError(f'Unknown output format "{output_format}". Choose one of: {choices}.')
    if output_format == "png":
        return "standard"
    return "vector"


def validate_model_slug(model):
    """Ensure a model identifier cannot inject URL paths, queries, or schemes."""
    if not isinstance(model, str) or not model or ".." in model or not MODEL_SLUG_RE.fullmatch(model):
        raise UserError(f'Invalid model identifier "{model}".')
    return model


def suggest_models(mode, provider, requested, models_config=None, limit=3):
    """Return up to `limit` curated model IDs matching an unprefixed, labeled, or misspelled query."""
    if not isinstance(requested, str) or not requested.strip():
        return []
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if provider not in cfg["providers"]:
        return []
    entries = _mode_models(cfg, mode, provider)
    needle = requested.strip().lower()

    exact = []
    for item in entries:
        model_id = item["id"]
        suffix = model_id.split("/", 1)[-1].lower()
        label = item.get("label", "").lower()
        if needle in (model_id.lower(), suffix, label) and model_id not in exact:
            exact.append(model_id)
            if len(exact) >= limit:
                return exact
    if exact:
        return exact

    candidates = {}
    for item in entries:
        model_id = item["id"]
        for key in (model_id.lower(), model_id.split("/", 1)[-1].lower(), item.get("label", "").lower()):
            if key and key not in candidates:
                candidates[key] = model_id

    import difflib

    matches = difflib.get_close_matches(needle, list(candidates.keys()), n=limit * 2, cutoff=0.6)
    fuzzy = []
    for match in matches:
        canonical = candidates[match]
        if canonical not in fuzzy:
            fuzzy.append(canonical)
            if len(fuzzy) >= limit:
                break
    return fuzzy


def validate_model_for_mode(mode, provider, model, models_config=None):
    """Validate that a model is permitted for the given mode and provider."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if provider not in cfg["providers"]:
        choices = ", ".join(cfg["providers_order"])
        raise UserError(f'Unknown provider "{provider}". Choose one of: {choices}.')

    validate_model_slug(model)
    mode_cfg = cfg["modes"][mode]
    mode_entries = _mode_models(cfg, mode, provider)
    curated_ids = {item["id"] for item in mode_entries}

    if provider in ("openai", "gemini"):
        if model not in curated_ids:
            allowed = ", ".join(sorted(curated_ids))
            suggestions = suggest_models(mode, provider, model, cfg)
            hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
            raise UserError(
                f'Model "{model}" is not in the curated {cfg["providers"][provider]["label"]} '
                f"list for {mode} mode.{hint} Choose one of: {allowed}."
            )
        return model

    if not mode_cfg.get("allow_openrouter_discovery", False):
        if model not in curated_ids:
            allowed = ", ".join(item["id"] for item in mode_entries)
            suggestions = suggest_models(mode, provider, model, cfg)
            hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
            raise UserError(
                f'Model "{model}" is not supported for {mode} mode on OpenRouter. '
                f"Dynamic discovery is disabled for this mode.{hint} Choose one of: {allowed}."
            )
        return model

    if model not in curated_ids and "/" not in model:
        suggestions = suggest_models(mode, provider, model, cfg)
        hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
        raise UserError(
            f'OpenRouter model "{model}" must use "provider/model" format or be in the curated list.{hint}'
        )
    return model


def resolve_provider(requested, mode, env, models_config=None):
    """Select an API provider from explicit request, mode env var, or key order."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    order = cfg["providers_order"]
    providers = cfg["providers"]

    if requested:
        if requested not in providers:
            raise UserError(f'Unknown provider "{requested}". Choose {", ".join(order)}.')
        env_name = providers[requested]["env"]
        if not _env_str(env, env_name):
            raise UserError(
                f"--provider {requested} requires {env_name}, which is not set. "
                f"Create a key at {providers[requested]['keys_at']}."
            )
        return requested

    env_provider, provider_env_name = _get_mode_env(mode, "provider", env)
    if env_provider:
        if env_provider not in providers:
            raise UserError(
                f'{provider_env_name}="{env_provider}" is invalid. Choose {", ".join(order)}.'
            )
        key_name = providers[env_provider]["env"]
        if not _env_str(env, key_name):
            raise UserError(
                f"{provider_env_name} selects {env_provider}, but {key_name} is not set. "
                f"Create a key at {providers[env_provider]['keys_at']}."
            )
        return env_provider

    for name in order:
        if _env_str(env, providers[name]["env"]):
            return name

    key_lines = "\n".join(
        f"  {providers[name]['env'].ljust(20)} # from {providers[name]['keys_at']}"
        for name in order
    )
    raise UserError(
        "No API image generation key found. Set one of:\n"
        f"{key_lines}\n"
        "On agent harnesses with a built-in image generation tool, Auto Mode works with no API key required."
    )


def resolve_model(mode, provider, requested=None, env=None, models_config=None):
    """Select and validate the model for the active mode and provider."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)
    if requested:
        return validate_model_for_mode(mode, provider, requested, cfg)

    env_model, model_env_name = _get_mode_env(mode, "model", env or {})
    if env_model:
        provider_env_name = MODE_ENV_VARS[mode]["provider"]
        try:
            return validate_model_for_mode(mode, provider, env_model, cfg)
        except UserError as err:
            raise UserError(
                f"{err} (from {model_env_name}; ensure {provider_env_name} matches)"
            ) from None

    return cfg["modes"][mode][provider]["default"]


def _find_device_option(style_config):
    """Return the device option spec from extra_options or legacy extra_option."""
    extra_options = style_config.get("extra_options")
    if isinstance(extra_options, dict):
        extra_options = [extra_options]
    if isinstance(extra_options, list):
        for opt in extra_options:
            if isinstance(opt, dict) and opt.get("name") == "device":
                return opt
    extra_option = style_config.get("extra_option")
    if isinstance(extra_option, dict) and extra_option.get("name") == "device":
        return extra_option
    return None


def resolve_device(device, style_config):
    """Validate and resolve --device against the style's device option."""
    device_opt = _find_device_option(style_config)
    if device_opt is None:
        if device is not None:
            raise UserError(f'Style "{style_config.get("style_key")}" does not accept --device.')
        return None
    chosen = device if device is not None else device_opt.get("default", "mobile")
    choices = device_opt.get("choices") or []
    if choices and chosen not in choices:
        raise UserError(f'Unknown device "{chosen}". Choose one of: {", ".join(choices)}.')
    return chosen


def resolve_size(size, style_config, device=None):
    """Resolve explicit WxH (256..4096) or style/device default dimensions."""
    if size is not None:
        if not isinstance(size, str):
            raise UserError(f'--size must look like 1536x1024, got "{size}".')
        parts = size.split("x")
        if len(parts) != 2 or not all(p.isascii() and p.isdigit() for p in parts):
            raise UserError(f'--size must look like 1536x1024, got "{size}".')
        w, h = int(parts[0]), int(parts[1])
        if not (MIN_DIMENSION <= w <= MAX_DIMENSION and MIN_DIMENSION <= h <= MAX_DIMENSION):
            raise UserError(
                f'--size dimensions must be between {MIN_DIMENSION} and {MAX_DIMENSION}, got "{size}".'
            )
        return f"{w}x{h}"

    device_sizes = style_config.get("device_sizes")
    if isinstance(device_sizes, dict) and device and device in device_sizes:
        return device_sizes[device]
    if device_sizes is None and style_config.get("style_key") == "mockup" and device == "desktop":
        return "1536x1024"
    return style_config.get("default_size", "1536x1024")


def size_to_aspect(size):
    """Convert WxH pixel string into the nearest standard aspect ratio by log-ratio distance."""
    import math

    w, h = (int(n) for n in size.split("x"))
    ratio = w / h
    return min(STANDARD_ASPECTS, key=lambda pair: abs(math.log(ratio / pair[1])))[0]


def required_headers_for_style(style_config, variant=None):
    """Return required prompt headers for a style, validating variant if defined."""
    variants = style_config.get("variants")
    if variants:
        chosen = variant or style_config.get("default_variant")
        if chosen is None:
            for opt in style_config.get("extra_options") or []:
                if isinstance(opt, dict) and opt.get("name") == "variant":
                    chosen = opt.get("default")
                    break
        if chosen not in variants:
            allowed = ", ".join(variants)
            raise UserError(f'Unknown variant "{chosen}". Choose one of: {allowed}.')
        return variants[chosen]["required_headers"]
    if variant:
        raise UserError(f'Style "{style_config.get("style_key")}" does not accept --variant.')
    return style_config.get("required_headers", [])


def _header_prefix(line: str) -> str | None:
    """Return the normalized header name for an unindented 'HEADER [(note)]:' line, or None."""
    if not line or line[0].isspace() or ":" not in line:
        return None
    prefix = line.split(":", 1)[0].rstrip()
    if prefix.endswith(")"):
        lparen = prefix.rfind("(")
        if lparen >= 0 and ")" not in prefix[lparen + 1 : -1]:
            return prefix[:lparen].rstrip()
    return prefix


def prompt_gaps(prompt, style_config, variant=None):
    """Check prompt word count, required headers, empty sections, duplicates, and unresolved template brackets."""
    gaps = []
    words = len(prompt.split())
    if words < PROMPT_MIN_WORDS:
        gaps.append(f"only {words} words, and a prompt needs at least {PROMPT_MIN_WORDS}")
    required = required_headers_for_style(style_config, variant=variant)
    needed_alts: dict[str, list[str]] = {}
    ordered_required: list[str] = []
    for header in required:
        alts = [part.strip() for part in header.split("|") if part.strip()]
        if not alts:
            continue
        ordered_required.append(header)
        for alt in alts:
            alt_owners = needed_alts.setdefault(alt, [])
            if header not in alt_owners:
                alt_owners.append(header)

    raw_known = style_config.get("known_headers")
    stop_headers: set[str] | None = (
        set(needed_alts.keys()) | set(raw_known)
        if isinstance(raw_known, list) and raw_known
        else None
    )

    matched_headers: dict[str, bool] = {}
    duplicate_headers: list[str] = []
    if needed_alts:
        lines = prompt.splitlines()
        line_count = len(lines)
        for idx, line in enumerate(lines):
            if not line or line[0].isspace() or ":" not in line:
                continue
            before_colon, after_colon = line.split(":", 1)
            prefix = before_colon.rstrip()
            owners: list[str] | None = needed_alts.get(prefix)
            if owners is None and prefix.endswith(")"):
                lparen = prefix.rfind("(")
                if lparen >= 0 and ")" not in prefix[lparen + 1 : -1]:
                    owners = needed_alts.get(prefix[:lparen].rstrip())
            if not owners:
                continue
            already_seen = [header for header in owners if header in matched_headers]
            if already_seen:
                for header in already_seen:
                    if header not in duplicate_headers:
                        duplicate_headers.append(header)
            if all(header in matched_headers for header in owners):
                continue
            has_content = bool(after_colon.strip())
            if not has_content:
                for nxt_idx in range(idx + 1, line_count):
                    nxt = lines[nxt_idx]
                    if not nxt.strip():
                        continue
                    if stop_headers is not None:
                        if _header_prefix(nxt) in stop_headers:
                            break
                    elif ALL_CAPS_HEADER_RE.match(nxt):
                        break
                    has_content = True
                    break
            for header in owners:
                if header not in matched_headers:
                    matched_headers[header] = has_content

    missing = []
    empty = []
    for header in ordered_required:
        if header not in matched_headers:
            missing.append(header)
        elif not matched_headers[header]:
            empty.append(header)
    if missing:
        plural = "s" if len(missing) > 1 else ""
        gaps.append(f"missing section{plural}: {', '.join(missing)}")
    if empty:
        plural = "s" if len(empty) > 1 else ""
        gaps.append(f"empty section{plural}: {', '.join(empty)}")
    if duplicate_headers:
        plural = "s" if len(duplicate_headers) > 1 else ""
        gaps.append(f"duplicate section{plural}: {', '.join(duplicate_headers)}")
    stripped = QUOTED_STRING_RE.sub("", prompt) if '"' in prompt else prompt
    if "[" in stripped:
        unresolved = list(dict.fromkeys(TEMPLATE_BRACKET_RE.findall(stripped)))
        if unresolved:
            preview = ", ".join(unresolved[:3])
            if len(unresolved) > 3:
                preview += f" (+{len(unresolved) - 3} more)"
            gaps.append(f"contains unresolved template bracket(s): {preview}")
    return gaps


def validate_refs_for_model(ref_count, model, models_config=None):
    """Fail fast when reference image count is unsupported or exceeds the model's cap."""
    if ref_count <= 0:
        return
    cfg = models_config or get_models_config()
    catalog = cfg.get("catalog")
    meta = catalog.get(model) if isinstance(catalog, dict) else None
    if isinstance(meta, dict):
        supports_ref = bool(meta.get("supports_ref", False))
        max_refs = int(meta.get("max_refs", 0))
        if not supports_ref or max_refs <= 0:
            raise UserError(
                f'Model "{model}" does not support --ref reference images. '
                "Choose a ref-capable model or omit --ref."
            )
        if ref_count > max_refs:
            raise UserError(
                f'Model "{model}" accepts at most {max_refs} reference image(s), got {ref_count}.'
            )
        return
    if ref_count > MAX_UNLISTED_REFS:
        raise UserError(
            f'Too many reference images for unlisted model "{model}" '
            f"(max {MAX_UNLISTED_REFS}, got {ref_count})."
        )


def _model_timeout_seconds(cfg, mode, provider, model):
    """Look up optional per-model timeout_seconds from models.json."""
    try:
        entries = _mode_models(cfg, mode, provider)
    except (KeyError, TypeError):
        return GENERATE_TIMEOUT_SECONDS
    for item in entries:
        if isinstance(item, dict) and item.get("id") == model:
            val = item.get("timeout_seconds")
            if isinstance(val, (int, float)) and val > 0:
                return val
    return GENERATE_TIMEOUT_SECONDS


def build_status_report(mode, env, style_config=None, models_config=None):
    """Build non-secret status text showing key availability, env defaults, and models."""
    cfg = models_config or get_models_config()
    mode = normalize_mode(mode)

    env_provider, provider_env_name = _get_mode_env(mode, "provider", env)
    env_model, model_env_name = _get_mode_env(mode, "model", env)

    selected_provider = env_provider
    if not selected_provider:
        for name in cfg["providers_order"]:
            if _env_str(env, cfg["providers"][name]["env"]):
                selected_provider = name
                break

    lines = []
    if style_config:
        lines.append(f"Skill: {style_config['name']} (default size {style_config['default_size']})")
    lines.append(f"Mode: {mode}")
    lines.append(
        f"Env overrides: {provider_env_name}={env_provider or '(unset)'}, "
        f"{model_env_name}={env_model or '(unset)'}"
    )
    lines.append("")
    lines.append("Providers (API Mode):")

    for name in cfg["providers_order"]:
        p = cfg["providers"][name]
        has_key = bool(_env_str(env, p["env"]))
        state = "available" if has_key else f"missing {p['env']}"
        default_tag = f" [selected by {provider_env_name}]" if env_provider == name else ""
        lines.append(f"  {name.ljust(12)} {p['label'].ljust(12)} {state}{default_tag}")

        mode_entry = cfg["modes"][mode][name]
        mode_models = _mode_models(cfg, mode, name)
        use_override = bool(env_model) and name == selected_provider
        active_model = env_model if use_override else mode_entry["default"]
        for item in mode_models:
            marker = "*" if item["id"] == active_model else " "
            lines.append(f"    {marker} {item['id']} ({item['label']})")
        if use_override and env_model not in {m["id"] for m in mode_models}:
            lines.append(f"    * {env_model} (from {model_env_name})")

    discovery_state = (
        "enabled (run discover-openrouter)"
        if cfg["modes"][mode]["allow_openrouter_discovery"]
        else "disabled (hardcoded list only)"
    )
    lines.append("")
    lines.append(f"OpenRouter discovery: {discovery_state}")
    return "\n".join(lines)
