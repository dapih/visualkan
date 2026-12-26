"""Output path validation, atomic writes, CLI argument parsing, command handlers, and main()."""

import os
import sys
from typing import Any

from .briefs import format_brief_markdown, parse_brief_markdown
from .constants import (
    BOOL_FLAGS,
    BOOL_VALUE_TOKENS,
    DEFAULT_BATCH_WORKERS,
    DEFAULT_OUTPUT_DIR,
    FRAME_RE,
    MAX_BATCH_FRAMES,
    MAX_BATCH_WORKERS,
    MAX_REF_IMAGE_BYTES,
    PREFIX_RE,
    QUALITY_MAP_OPENAI,
    REF_IMAGE_MIME,
    REPEATABLE_FLAGS,
    STYLE_CONFIG,
    TIMESTAMP_FORMAT,
    TIMESTAMP_RE,
    UserError,
)
from .http_client import _redact_secrets
from .models import (
    build_status_report,
    format_to_mode,
    get_models_config,
    normalize_mode,
    prompt_gaps,
    resolve_device,
    resolve_model,
    resolve_provider,
    resolve_size,
    size_to_aspect,
    validate_refs_for_model,
)
from .providers import _fetch_and_prepare_image, discover_openrouter_models
from .svg import detect_format, sanitize_svg
from .themes import derive_theme_from_color, get_theme_presets, parse_theme_profile, retheme_svg


def sanitize_prefix(prefix):
    """Reject empty or path-traversal filename prefixes."""
    if not isinstance(prefix, str) or not prefix or prefix in (".", ".."):
        raise UserError(f'Invalid output prefix "{prefix}".')
    if "/" in prefix or "\\" in prefix or ".." in prefix or not PREFIX_RE.fullmatch(prefix):
        raise UserError(
            f'Invalid output prefix "{prefix}". Use only letters, numbers, dots, underscores, or hyphens.'
        )
    return prefix


def validate_output_dir(raw_output, skill_root=None, create=False):
    """Validate an output directory without allowing traversal, symlinks, or .git writes."""
    from pathlib import Path

    if not isinstance(raw_output, str) or not raw_output.strip() or "\x00" in raw_output:
        raise UserError(f'Invalid output directory "{raw_output}".')

    raw_path = Path(raw_output)
    if ".." in raw_path.parts:
        raise UserError(f'Refusing parent-directory traversal in --output "{raw_output}".')

    candidate = raw_path if raw_path.is_absolute() else (Path.cwd() / raw_path)
    # Ignore macOS /var and /tmp system-level symlinks while catching any user/workspace symlink.
    for path_check in [candidate, *candidate.parents]:
        if path_check.as_posix() in ("/", "/var", "/tmp"):
            continue
        if os.path.islink(path_check):
            raise UserError(f'Refusing symlinked output path "{path_check}".')

    if any(part.lower() == ".git" for part in candidate.parts):
        raise UserError(f'Refusing to write inside a .git directory: "{candidate}".')

    resolved = candidate.resolve()
    if any(part.lower() == ".git" for part in resolved.parts):
        raise UserError(f'Refusing to write inside a .git directory: "{resolved}".')

    if skill_root is not None:
        root_resolved = Path(skill_root).resolve()
        if resolved == root_resolved or root_resolved in resolved.parents:
            raise UserError(f'Refusing to write inside the skill directory: "{resolved}".')

    if create:
        ensure_output_dir(resolved)
    return resolved


def ensure_output_dir(resolved_dir):
    """Create a pre-validated output directory and re-check it is not a symlink."""
    if os.path.islink(resolved_dir):
        raise UserError(f'Refusing symlinked output directory "{resolved_dir}".')
    try:
        resolved_dir.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        raise UserError(f'Could not create output directory "{resolved_dir}": {err}') from None
    if os.path.islink(resolved_dir):
        raise UserError(f'Refusing symlinked output directory "{resolved_dir}".')
    return resolved_dir


def _parse_frame_tuple(frame):
    """Parse and validate a frame tag into (idx, total) with 1 <= idx <= total."""
    if not isinstance(frame, str):
        raise UserError(f'Invalid --frame "{frame}". Expected format like 1of4.')
    match = FRAME_RE.fullmatch(frame)
    if not match:
        raise UserError(f'Invalid --frame "{frame}". Expected format like 1of4.')
    idx, total = int(match.group(1)), int(match.group(2))
    if idx > total:
        raise UserError(
            f'Invalid --frame "{frame}". Frame index {idx} exceeds total {total}.'
        )
    return idx, total


def validate_frame(frame):
    """Validate an optional --frame identifier like 1of4."""
    if frame is None:
        return None
    idx, total = _parse_frame_tuple(frame)
    return f"{idx}of{total}"


def validate_timestamp(timestamp):
    """Validate an optional --timestamp identifier in YYYYMMDD_HHMMSS format."""
    if timestamp is None:
        return None
    if not isinstance(timestamp, str) or not TIMESTAMP_RE.fullmatch(timestamp):
        raise UserError(
            f'Invalid --timestamp "{timestamp}". Expected format YYYYMMDD_HHMMSS.'
        )
    from datetime import datetime

    try:
        datetime.strptime(timestamp, TIMESTAMP_FORMAT)
    except ValueError:
        raise UserError(
            f'Invalid --timestamp "{timestamp}". Expected a valid calendar date and time.'
        ) from None
    return timestamp


def _path_occupied(path):
    """Return True if a path exists or is a dangling symlink."""
    from pathlib import Path

    p = Path(path)
    return p.exists() or os.path.islink(p)


def timestamped_output_path(
    directory, prefix, exists, ext="png", now=None, frame=None, timestamp=None
):
    """Build <prefix>_<yyyymmdd>_<hhmmss>[_f<frame>].<ext>, suffixing same-second collisions."""
    from datetime import datetime
    from pathlib import Path

    safe_prefix = sanitize_prefix(prefix)
    safe_frame = validate_frame(frame)
    safe_timestamp = validate_timestamp(timestamp)
    stamp = safe_timestamp or (now or datetime.now()).strftime(TIMESTAMP_FORMAT)
    out_dir = Path(directory)
    stem = f"{safe_prefix}_{stamp}_f{safe_frame}" if safe_frame else f"{safe_prefix}_{stamp}"
    candidate = out_dir / f"{stem}.{ext}"
    if not exists(candidate):
        return candidate
    for n in range(2, 1000):
        candidate = out_dir / f"{stem}_{n}.{ext}"
        if not exists(candidate):
            return candidate
    raise UserError(f'Could not find a free filename for "{stem}" in {out_dir}.')


def _store_flag(flags, key, value):
    if key in REPEATABLE_FLAGS:
        if not isinstance(value, str) or not value:
            raise UserError(f"--{key} PATH is required.")
        existing = flags.get(key)
        if existing is None:
            flags[key] = [value]
        else:
            existing.append(value)
        return
    if key in flags:
        raise UserError(f"Duplicate flag: --{key}")
    flags[key] = value


def parse_args(argv):
    """Split CLI arguments into --flag values and positional command tokens."""
    flags: dict[str, Any] = {}
    positional = []
    i = 0
    end_of_options = False
    while i < len(argv):
        arg = argv[i]
        if end_of_options:
            positional.append(arg)
            i += 1
            continue
        if arg == "--":
            end_of_options = True
            i += 1
            continue
        if arg.startswith("--"):
            body = arg[2:]
            if "=" in body:
                key, value = body.split("=", 1)
                _store_flag(flags, key, value)
            else:
                key = body
                nxt = argv[i + 1] if i + 1 < len(argv) else None
                if key in BOOL_FLAGS:
                    if nxt is not None and nxt.strip().lower() in BOOL_VALUE_TOKENS:
                        _store_flag(flags, key, nxt)
                        i += 1
                    else:
                        _store_flag(flags, key, True)
                elif nxt is None or nxt.startswith("--"):
                    _store_flag(flags, key, True)
                else:
                    _store_flag(flags, key, nxt)
                    i += 1
        else:
            positional.append(arg)
        i += 1
    return flags, positional


def _require_str_flag(flags, name):
    val = flags.get(name)
    if not isinstance(val, str) or not val:
        raise UserError(f"--{name} VALUE is required.")
    return val


def _optional_str_flag(flags, name):
    val = flags.get(name)
    if val is None:
        return None
    if not isinstance(val, str) or not val:
        raise UserError(f"--{name} VALUE is required.")
    return val


def _validate_allowed_flags(flags, allowed_flags):
    unknown = [f for f in flags if f not in allowed_flags]
    if unknown:
        raise UserError(f"Unknown flags: {', '.join('--' + f for f in unknown)}")


def _read_prompt_input(prompt_file, stdin=None):
    """Read prompt text from a file path or '-' (stdin), wrapping I/O errors."""
    if prompt_file == "-":
        stream = stdin if stdin is not None else sys.stdin
        try:
            raw = stream.read()
            text = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
        except (OSError, UnicodeDecodeError) as err:
            raise UserError(f"Could not read prompt from stdin: {err}") from None
    else:
        from pathlib import Path

        prompt_path = Path(prompt_file)
        if not prompt_path.is_file():
            raise UserError(f"Prompt file not found: {prompt_file}")
        try:
            text = prompt_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            raise UserError(f"Could not read prompt file {prompt_file}: {err}") from None

    prompt = text.strip()
    if not prompt:
        raise UserError(f"Prompt file is empty: {prompt_file}")
    return prompt


def _read_binary_input(input_file, stdin=None):
    """Read raw bytes from a file path or '-' (stdin), wrapping I/O errors."""
    if input_file == "-":
        stream = stdin if stdin is not None else sys.stdin
        try:
            if hasattr(stream, "buffer"):
                data = stream.buffer.read()
            else:
                chunk = stream.read()
                data = chunk if isinstance(chunk, (bytes, bytearray)) else str(chunk).encode("utf-8")
        except (OSError, UnicodeEncodeError) as err:
            raise UserError(f"Could not read input from stdin: {err}") from None
    else:
        from pathlib import Path

        input_path = Path(input_file)
        if not input_path.is_file():
            raise UserError(f"Input file not found: {input_file}")
        try:
            data = input_path.read_bytes()
        except OSError as err:
            raise UserError(f"Could not read input file {input_file}: {err}") from None

    if not bytes(data).strip():
        raise UserError(f"Input file is empty: {input_file}")
    return bytes(data)


def _write_exclusive_bytes(out_path, data):
    """Write output bytes atomically without overwriting existing files or following symlinks."""
    import tempfile
    from pathlib import Path

    if os.path.islink(out_path):
        raise UserError(f'Refusing symlinked output file "{out_path}".')
    tmp_path: Path | None = None
    try:
        fd, tmp_name = tempfile.mkstemp(
            dir=out_path.parent, prefix=f".{out_path.name}.", suffix=".tmp"
        )
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
        try:
            os.link(tmp_path, out_path)
        except FileExistsError as err:
            raise UserError(f'Could not write output file "{out_path}": {err}') from None
        except OSError:
            # Filesystems without hard-link support fall back to exclusive create.
            with open(out_path, "xb") as fh:
                fh.write(data)
    except (FileExistsError, OSError) as err:
        raise UserError(f'Could not write output file "{out_path}": {err}') from None
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def _parse_bool_flag(flags, name):
    """Parse an optional boolean flag strictly (bare flag, true/1, false/0)."""
    val = flags.get(name)
    if val is None:
        return False
    if isinstance(val, bool):
        return val
    if isinstance(val, str):
        lowered = val.strip().lower()
        if lowered in ("true", "1"):
            return True
        if lowered in ("false", "0"):
            return False
    raise UserError(f'--{name} expects true/false (or no value), got "{val}".')


def _delete_temp_file_on_success(should_delete, path_obj):
    if should_delete and path_obj is not None and path_obj.is_file():
        path_obj.unlink(missing_ok=True)


def _parse_batch_frames(raw_text, style_config, variant=None):
    """Parse and pre-flight validate a batch-generate JSON payload before any API call."""
    import json

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as err:
        raise UserError(f"Batch input is not valid JSON: {err}") from None

    if not isinstance(payload, dict):
        raise UserError("Batch input must be a JSON object with a \"frames\" array.")

    raw_frames = payload.get("frames")
    if not isinstance(raw_frames, list) or not raw_frames:
        raise UserError("Batch input must include a non-empty \"frames\" array.")
    if len(raw_frames) > MAX_BATCH_FRAMES:
        raise UserError(
            f"Batch input exceeds maximum of {MAX_BATCH_FRAMES} frames (got {len(raw_frames)})."
        )

    total = len(raw_frames)
    frames = []
    seen_tuples = set()
    declared_totals = set()
    for idx, item in enumerate(raw_frames, start=1):
        if not isinstance(item, dict):
            raise UserError(f"Batch frame #{idx} must be a JSON object.")
        raw_prompt = item.get("prompt")
        if not isinstance(raw_prompt, str) or not raw_prompt.strip():
            raise UserError(f"Batch frame #{idx} must include a non-empty \"prompt\" string.")
        prompt_text = raw_prompt.strip()

        raw_frame = item.get("frame")
        frame_tuple = (
            _parse_frame_tuple(f"{idx}of{total}")
            if raw_frame is None
            else _parse_frame_tuple(raw_frame)
        )
        frame_tag = f"{frame_tuple[0]}of{frame_tuple[1]}"
        if frame_tuple in seen_tuples:
            raise UserError(f'Duplicate frame tag "{frame_tag}" in batch.')
        seen_tuples.add(frame_tuple)
        declared_totals.add(frame_tuple[1])
        frames.append({"frame": frame_tag, "prompt": prompt_text})

    if len(declared_totals) > 1:
        totals_list = ", ".join(str(t) for t in sorted(declared_totals))
        raise UserError(f"Mixed frame totals in batch ({totals_list}). Use one consistent total.")

    failures = []
    for entry in frames:
        gaps = prompt_gaps(entry["prompt"], style_config, variant=variant)
        if gaps:
            failures.append(f'  - Frame {entry["frame"]}: {"; ".join(gaps)}')
    if failures:
        listed = "\n".join(failures)
        raise UserError(
            f"Prompt does not meet style requirements for {style_config['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the failing prompt(s)."
        )
    return frames


def _resolve_max_workers(raw_value, frame_count):
    """Validate optional --max-workers (1..MAX_BATCH_WORKERS) and clamp to frame_count."""
    if raw_value is None:
        return min(DEFAULT_BATCH_WORKERS, frame_count)
    if (
        isinstance(raw_value, bool)
        or not isinstance(raw_value, str)
        or not raw_value.isascii()
        or not raw_value.isdigit()
    ):
        raise UserError(
            f'--max-workers must be an integer between 1 and {MAX_BATCH_WORKERS}, got "{raw_value}".'
        )
    parsed = int(raw_value)
    if not (1 <= parsed <= MAX_BATCH_WORKERS):
        raise UserError(
            f'--max-workers must be between 1 and {MAX_BATCH_WORKERS}, got "{raw_value}".'
        )
    return min(parsed, frame_count)


def _prepare_generation_context(flags, env, style_config):
    """Validate shared generation flags and resolve provider, model, sizing, and output path."""
    from pathlib import Path

    output_format = _optional_str_flag(flags, "output-format") or "png"
    mode = format_to_mode(output_format)
    variant = _optional_str_flag(flags, "variant")
    requested_provider = _optional_str_flag(flags, "provider")
    requested_model = _optional_str_flag(flags, "model")
    device = resolve_device(_optional_str_flag(flags, "device"), style_config)
    size = resolve_size(_optional_str_flag(flags, "size"), style_config, device=device)
    quality = _optional_str_flag(flags, "quality") or "high"
    if quality not in QUALITY_MAP_OPENAI:
        choices = ", ".join(QUALITY_MAP_OPENAI)
        raise UserError(f'Unknown quality "{quality}". Choose one of: {choices}.')
    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    prefix = sanitize_prefix(
        _optional_str_flag(flags, "prefix") or style_config.get("prefix", "visualkan")
    )
    provider = resolve_provider(requested_provider, mode, env)
    model = resolve_model(mode, provider, requested=requested_model, env=env)
    cfg = get_models_config()
    sizing = f"aspect {size_to_aspect(size)}" if provider == "openrouter" else size
    return {
        "output_format": output_format,
        "mode": mode,
        "variant": variant,
        "provider": provider,
        "model": model,
        "device": device,
        "size": size,
        "quality": quality,
        "out_dir": out_dir,
        "prefix": prefix,
        "cfg": cfg,
        "sizing": sizing,
    }


def cmd_status(flags, env=None):
    _validate_allowed_flags(flags, {"mode"})
    env = env if env is not None else os.environ
    mode = normalize_mode(_optional_str_flag(flags, "mode") or "standard")
    print(build_status_report(mode, env, style_config=STYLE_CONFIG))


def cmd_discover_openrouter(flags, env=None):
    _validate_allowed_flags(flags, {"mode"})
    env = env if env is not None else os.environ
    mode = normalize_mode(_optional_str_flag(flags, "mode") or "standard")
    rows = discover_openrouter_models(env, mode=mode)
    if not rows:
        print("No OpenRouter image models returned.")
        return
    print("Model ID | Provider | Release Date | Pricing")
    print("--- | --- | --- | ---")
    for row in rows:
        print(f"{row['id']} | {row['provider']} | {row['release_date']} | {row['pricing']}")
    print(
        "\nESTIMATE: Live OpenRouter prices may change without notice; "
        "verify current rates on openrouter.ai before large batches."
    )


def cmd_validate_prompt(flags, stdin=None):
    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    _validate_allowed_flags(flags, {"prompt-file", "variant"})
    prompt_file = _require_str_flag(flags, "prompt-file")
    variant = _optional_str_flag(flags, "variant")
    prompt = _read_prompt_input(prompt_file, stdin=stdin)
    gaps = prompt_gaps(prompt, STYLE_CONFIG, variant=variant)
    if gaps:
        listed = "\n".join(f"  - {g}" for g in gaps)
        raise UserError(
            f"Prompt does not meet style requirements for {STYLE_CONFIG['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the prompt."
        )
    print("OK")


def cmd_sanitize_svg(flags, stdin=None):
    from pathlib import Path

    _validate_allowed_flags(
        flags, {"input-file", "output", "prefix", "frame", "timestamp", "delete-input-file"}
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    input_path = Path(input_file) if input_file != "-" else None

    raw_data = _read_binary_input(input_file, stdin=stdin)
    actual_ext = detect_format(raw_data)
    if actual_ext != "svg":
        raise UserError(f'Expected SVG input, but detected "{actual_ext}" data instead.')
    cleaned = sanitize_svg(raw_data)

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
    prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
    frame = validate_frame(_optional_str_flag(flags, "frame"))
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(
        out_dir, prefix, _path_occupied, "svg", frame=frame, timestamp=timestamp
    )
    _write_exclusive_bytes(out_path, cleaned)
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_input_file, input_path)


def cmd_write_brief(flags, stdin=None):
    """Write a companion Markdown run brief safely with exclusive-create guards."""
    import json
    from pathlib import Path

    _validate_allowed_flags(
        flags, {"input-file", "output", "prefix", "timestamp", "delete-input-file"}
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    input_path = Path(input_file) if input_file != "-" else None

    raw_text = _read_prompt_input(input_file, stdin=stdin)
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as err:
        raise UserError(f"Brief input is not valid JSON: {err}") from None

    markdown_text = format_brief_markdown(payload, style_config=STYLE_CONFIG)

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
    prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(
        out_dir, prefix, _path_occupied, "md", timestamp=timestamp
    )
    _write_exclusive_bytes(out_path, markdown_text.encode("utf-8"))
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_input_file, input_path)


def cmd_read_brief(flags, stdin=None):
    """Parse a companion Markdown brief and apply optional rerun/override flags."""
    _validate_allowed_flags(
        flags, {"input-file", "style", "model", "size", "format", "language", "regenerate"}
    )
    input_file = _require_str_flag(flags, "input-file")
    raw_text = _read_prompt_input(input_file, stdin=stdin)
    parsed = parse_brief_markdown(raw_text)

    overrides: dict[str, Any] = {}
    for key in ("style", "model", "language"):
        val = _optional_str_flag(flags, key)
        if val is not None:
            overrides[key] = val

    raw_size = _optional_str_flag(flags, "size")
    if raw_size is not None:
        overrides["size"] = resolve_size(raw_size, STYLE_CONFIG or {})

    raw_format = _optional_str_flag(flags, "format")
    if raw_format is not None:
        format_to_mode(raw_format)
        overrides["format"] = raw_format

    raw_regen = _optional_str_flag(flags, "regenerate")
    regen_frame = None
    if raw_regen is not None:
        if not raw_regen.isascii() or not raw_regen.isdigit():
            raise UserError(f'--regenerate must be a positive integer frame number, got "{raw_regen}".')
        regen_frame = int(raw_regen)
        total_frames = len(parsed["final_prompts"])
        if regen_frame < 1 or regen_frame > total_frames:
            raise UserError(
                f"--regenerate {regen_frame} is out of range; brief contains {total_frames} prompt(s)."
            )
        overrides["regenerate"] = regen_frame

    fm = parsed["frontmatter"]
    params = parsed["parameters"]
    settings: dict[str, Any] = {
        "style": overrides.get("style") or fm.get("style") or params.get("style"),
        "model": overrides.get("model") or fm.get("image_model") or params.get("image_model"),
        "size": overrides.get("size") or fm.get("size") or params.get("size"),
        "format": overrides.get("format") or fm.get("format") or params.get("format"),
        "language": overrides.get("language") or fm.get("language") or params.get("language"),
        "quality": fm.get("quality") or params.get("quality"),
        "draw_feel": fm.get("draw_feel") or params.get("draw_feel"),
        "density": fm.get("density") or params.get("density"),
        "frames": fm.get("frames") or params.get("frames"),
        "options": fm.get("options") if isinstance(fm.get("options"), dict) else {},
    }
    parsed["overrides"] = overrides
    parsed["settings"] = settings
    if regen_frame is not None:
        parsed["regenerate_frame"] = regen_frame
        parsed["selected_prompt"] = parsed["final_prompts"][regen_frame - 1]

    import json

    print(json.dumps(parsed, indent=2, ensure_ascii=False))


def _resolve_retheme_palette(flags):
    """Resolve retheme-svg palette from exactly one input source."""
    preset_name = _optional_str_flag(flags, "preset")
    primary_color = _optional_str_flag(flags, "primary-color")
    palette_json = _optional_str_flag(flags, "palette")
    profile_file = _optional_str_flag(flags, "profile-file")
    chosen = [bool(preset_name), bool(primary_color), bool(palette_json), bool(profile_file)]
    if sum(chosen) != 1:
        raise UserError(
            "Provide exactly one of --preset, --primary-color, --palette, or --profile-file."
        )
    theme_mode = _optional_str_flag(flags, "mode") or "light"
    if theme_mode not in ("light", "dark"):
        raise UserError(f'Unknown --mode "{theme_mode}". Choose "light" or "dark".')

    if preset_name:
        presets_doc = get_theme_presets()
        presets = presets_doc.get("presets", {})
        if preset_name not in presets:
            allowed = ", ".join(sorted(presets))
            raise UserError(f'Unknown preset "{preset_name}". Choose one of: {allowed}.')
        return presets[preset_name][theme_mode]
    if primary_color:
        return derive_theme_from_color(primary_color, mode=theme_mode)
    if palette_json:
        return parse_theme_profile(palette_json)
    assert profile_file is not None
    profile_text = _read_prompt_input(profile_file)
    return parse_theme_profile(profile_text)


def cmd_retheme_svg(flags, stdin=None):
    """Retheme standalone SVG locally with zero API calls, enforcing sanitize_svg and xb writes."""
    from pathlib import Path

    _validate_allowed_flags(
        flags,
        {
            "input-file",
            "output",
            "prefix",
            "timestamp",
            "preset",
            "mode",
            "primary-color",
            "palette",
            "profile-file",
            "title",
            "id-prefix",
            "delete-input-file",
        },
    )
    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    input_path = Path(input_file) if input_file != "-" else None

    raw_data = _read_binary_input(input_file, stdin=stdin)
    actual_ext = detect_format(raw_data)
    if actual_ext != "svg":
        raise UserError(f'Expected SVG input, but detected "{actual_ext}" data instead.')

    palette = _resolve_retheme_palette(flags)
    title = _optional_str_flag(flags, "title")
    id_prefix = _optional_str_flag(flags, "id-prefix")
    rethemed = retheme_svg(raw_data, palette, title=title, id_prefix=id_prefix)

    skill_root = Path(__file__).resolve().parent.parent
    raw_output = _optional_str_flag(flags, "output") or DEFAULT_OUTPUT_DIR
    out_dir = validate_output_dir(raw_output, skill_root=skill_root, create=False)
    default_prefix = (STYLE_CONFIG or {}).get("prefix", "visualkan")
    prefix = sanitize_prefix(_optional_str_flag(flags, "prefix") or default_prefix)
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(out_dir, prefix, _path_occupied, "svg", timestamp=timestamp)
    _write_exclusive_bytes(out_path, rethemed)
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_input_file, input_path)


def _load_reference_image(raw_path: str) -> dict[str, Any]:
    """Validate and load a single raster PNG, JPEG, or WEBP reference image."""
    from pathlib import Path

    if not isinstance(raw_path, str) or not raw_path.strip():
        raise UserError("--ref PATH is required.")
    candidate = Path(raw_path)
    if ".." in candidate.parts:
        raise UserError(f'Refusing path traversal in --ref "{raw_path}".')
    if os.path.islink(candidate):
        raise UserError(f'Refusing symlinked reference image "{raw_path}".')
    for parent in candidate.parents:
        if os.path.islink(parent):
            raise UserError(f'Refusing reference image under symlinked directory "{raw_path}".')
    if not candidate.is_file():
        raise UserError(f'Reference image not found: "{raw_path}".')
    try:
        data = candidate.read_bytes()
    except OSError as err:
        raise UserError(f'Could not read reference image "{raw_path}": {err}') from None
    if not data:
        raise UserError(f'Reference image is empty: "{raw_path}".')
    if len(data) > MAX_REF_IMAGE_BYTES:
        raise UserError(
            f'Reference image "{raw_path}" exceeds maximum allowed size of {MAX_REF_IMAGE_BYTES} bytes.'
        )
    ext = detect_format(data)
    if ext not in REF_IMAGE_MIME:
        raise UserError(
            f'Reference image "{raw_path}" must be PNG, JPEG, or WEBP (detected "{ext}").'
        )
    return {
        "filename": candidate.name,
        "mime_type": REF_IMAGE_MIME[ext],
        "data": data,
    }


def _load_reference_images(flags: dict[str, Any]) -> list[dict[str, Any]]:
    raw = flags.get("ref")
    if raw is None:
        return []
    paths = [raw] if isinstance(raw, str) else list(raw) if isinstance(raw, list) else []
    if not paths:
        raise UserError("--ref PATH is required.")
    return [_load_reference_image(p) for p in paths]


def cmd_generate(flags, env=None, stdin=None):
    from pathlib import Path

    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    env = env if env is not None else os.environ

    allowed_flags = {
        "prompt-file",
        "output-format",
        "provider",
        "model",
        "variant",
        "device",
        "size",
        "output",
        "prefix",
        "frame",
        "timestamp",
        "quality",
        "ref",
        "delete-prompt-file",
    }
    _validate_allowed_flags(flags, allowed_flags)

    prompt_file = _require_str_flag(flags, "prompt-file")
    delete_prompt_file = _parse_bool_flag(flags, "delete-prompt-file")
    prompt_path = Path(prompt_file) if prompt_file != "-" else None

    prompt = _read_prompt_input(prompt_file, stdin=stdin)
    output_format = _optional_str_flag(flags, "output-format") or "png"
    format_to_mode(output_format)
    variant = _optional_str_flag(flags, "variant")

    gaps = prompt_gaps(prompt, STYLE_CONFIG, variant=variant)
    if gaps:
        listed = "\n".join(f"  - {g}" for g in gaps)
        raise UserError(
            f"Prompt does not meet style requirements for {STYLE_CONFIG['name']}:\n"
            f"{listed}\nRead references/style-template.md and rebuild the prompt."
        )

    frame = validate_frame(_optional_str_flag(flags, "frame"))
    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp"))
    ctx = _prepare_generation_context(flags, env, STYLE_CONFIG)
    cfg = ctx["cfg"]
    provider = ctx["provider"]
    model = ctx["model"]
    size = ctx["size"]
    quality = ctx["quality"]
    out_dir = ctx["out_dir"]
    prefix = ctx["prefix"]
    ref_images = _load_reference_images(flags)
    validate_refs_for_model(len(ref_images), model, cfg)

    ref_note = f", {len(ref_images)} ref" if ref_images else ""
    print(
        f"Provider: {cfg['providers'][provider]['label']} "
        f"(model {model}, {output_format}, {ctx['sizing']}{ref_note})",
        file=sys.stderr,
    )

    data, ext = _fetch_and_prepare_image(
        provider,
        model,
        prompt,
        size,
        output_format,
        env,
        cfg,
        quality=quality,
        ref_images=ref_images or None,
    )

    ensure_output_dir(out_dir)
    out_path = timestamped_output_path(
        out_dir, prefix, _path_occupied, ext, frame=frame, timestamp=timestamp
    )
    _write_exclusive_bytes(out_path, data)
    print(out_path.resolve().as_posix())
    _delete_temp_file_on_success(delete_prompt_file, prompt_path)


def cmd_batch_generate(flags, env=None, stdin=None):
    """Validate a multi-frame JSON batch up front and generate frames concurrently."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime
    from pathlib import Path

    if STYLE_CONFIG is None:
        raise UserError("STYLE_CONFIG is not baked in. Run scripts/build_skills.py first.")
    env = env if env is not None else os.environ

    allowed_flags = {
        "input-file",
        "output-format",
        "provider",
        "model",
        "variant",
        "device",
        "size",
        "output",
        "prefix",
        "timestamp",
        "quality",
        "max-workers",
        "ref",
        "anchor-first",
        "delete-input-file",
    }
    _validate_allowed_flags(flags, allowed_flags)

    input_file = _require_str_flag(flags, "input-file")
    delete_input_file = _parse_bool_flag(flags, "delete-input-file")
    anchor_first = _parse_bool_flag(flags, "anchor-first")
    input_path = Path(input_file) if input_file != "-" else None

    raw_text = _read_prompt_input(input_file, stdin=stdin)
    output_format = _optional_str_flag(flags, "output-format") or "png"
    format_to_mode(output_format)
    if anchor_first and output_format != "png":
        raise UserError(
            "--anchor-first requires --output-format png because reference images must be raster PNG, JPEG, or WEBP."
        )
    variant = _optional_str_flag(flags, "variant")
    frames = _parse_batch_frames(raw_text, STYLE_CONFIG, variant=variant)

    timestamp = validate_timestamp(_optional_str_flag(flags, "timestamp")) or datetime.now().strftime(
        TIMESTAMP_FORMAT
    )
    max_workers = _resolve_max_workers(flags.get("max-workers"), len(frames))
    ctx = _prepare_generation_context(flags, env, STYLE_CONFIG)
    cfg = ctx["cfg"]
    provider = ctx["provider"]
    model = ctx["model"]
    size = ctx["size"]
    quality = ctx["quality"]
    out_dir = ctx["out_dir"]
    prefix = ctx["prefix"]
    ref_images = _load_reference_images(flags)
    required_ref_slots = len(ref_images) + (1 if anchor_first and len(frames) > 1 else 0)
    validate_refs_for_model(required_ref_slots, model, cfg)

    anchor_note = ", anchor-first" if anchor_first else ""
    ref_note = f", {len(ref_images)} ref" if ref_images else ""
    print(
        f"Provider: {cfg['providers'][provider]['label']} (model {model}, {output_format}, "
        f"{ctx['sizing']}, batch {len(frames)} frames, {max_workers} workers{anchor_note}{ref_note})",
        file=sys.stderr,
    )

    write_lock = threading.Lock()

    def _run_one(item, item_refs):
        try:
            data, ext = _fetch_and_prepare_image(
                provider,
                model,
                item["prompt"],
                size,
                output_format,
                env,
                cfg,
                quality=quality,
                ref_images=item_refs or None,
            )
            with write_lock:
                ensure_output_dir(out_dir)
                out_path = timestamped_output_path(
                    out_dir, prefix, _path_occupied, ext, frame=item["frame"], timestamp=timestamp
                )
                _write_exclusive_bytes(out_path, data)
            return {
                "frame": item["frame"],
                "status": "ok",
                "path": out_path.resolve().as_posix(),
                "ext": ext,
                "data": data,
            }
        except UserError as err:
            return {
                "frame": item["frame"],
                "status": "error",
                "error": str(err),
            }
        except Exception as err:
            return {
                "frame": item["frame"],
                "status": "error",
                "error": f"Unexpected {type(err).__name__}: {_redact_secrets(err)}",
            }

    anchor_path: str | None = None
    if anchor_first and len(frames) > 1:
        first_res = _run_one(frames[0], ref_images)
        if first_res["status"] != "ok":
            raise UserError(
                f"Anchor frame {first_res['frame']} failed (--timestamp {timestamp}): "
                f"{first_res['error']}. Remaining frames were not started."
            )
        anchor_path = first_res["path"]
        anchor_ext = first_res["ext"]
        anchor_ref = {
            "filename": Path(anchor_path).name,
            "mime_type": REF_IMAGE_MIME.get(anchor_ext, "image/png"),
            "data": first_res["data"],
        }
        follow_refs = [*ref_images, anchor_ref]
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_run_one, item, follow_refs) for item in frames[1:]]
            results = [first_res, *(future.result() for future in futures)]
    else:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(_run_one, item, ref_images) for item in frames]
            results = [future.result() for future in futures]

    for res in results:
        if res["status"] == "ok":
            print(res["path"])

    errors = [res for res in results if res["status"] == "error"]
    if errors:
        ok_count = len(results) - len(errors)
        failed_lines = "\n".join(
            f"  - Frame {res['frame']}: {res['error']}" for res in errors
        )
        failed_tags = ", ".join(res["frame"] for res in errors)
        if anchor_path:
            retry_hint = (
                f"Saved frames remain on disk; retry only the failed frame(s) ({failed_tags}) "
                f'with --timestamp {timestamp} --ref "{anchor_path}" '
                "(use generate --frame XofY for one frame, or batch-generate without --anchor-first for multiple)."
            )
        else:
            retry_hint = (
                f"Saved frames remain on disk; retry only the failed frame(s) ({failed_tags}) "
                f"with --timestamp {timestamp}."
            )
        raise UserError(
            f"Batch generation had failures ({ok_count}/{len(results)} succeeded; "
            f"--timestamp {timestamp}):\n{failed_lines}\n"
            f"{retry_hint}"
        )
    _delete_temp_file_on_success(delete_input_file, input_path)


RUNTIME_USAGE = """visualkan runtime

  python <this file> status [--mode standard|vector]
  python <this file> discover-openrouter [--mode standard]
  python <this file> validate-prompt --prompt-file PATH|- [--variant NAME]
  python <this file> sanitize-svg --input-file PATH|- [--output DIR] [--prefix NAME] [--frame TAG] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file [true|false]]
  python <this file> retheme-svg --input-file PATH|- (--preset NAME | --primary-color #HEX | --palette JSON | --profile-file PATH) [--mode light|dark] [--title TEXT] [--id-prefix PFX] [--output DIR] [--prefix NAME] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file [true|false]]
  python <this file> write-brief --input-file PATH|- [--output DIR] [--prefix NAME] [--timestamp YYYYMMDD_HHMMSS] [--delete-input-file [true|false]]
  python <this file> read-brief --input-file PATH|- [--style NAME] [--model ID] [--size WxH] [--format png|svg] [--language LANG] [--regenerate N]
  python <this file> generate --prompt-file PATH|- [--output-format png|svg] [--timestamp YYYYMMDD_HHMMSS] [--ref PATH ...] [options]
  python <this file> batch-generate --input-file PATH|- [--output-format png|svg] [--timestamp YYYYMMDD_HHMMSS] [--max-workers N] [--ref PATH ...] [--anchor-first] [options]
"""


def main(argv):
    flags, positional = parse_args(argv)
    if len(positional) > 1:
        extra = " ".join(positional[1:])
        raise UserError(f"Unexpected positional argument(s): {extra}")
    command = positional[0] if positional else None
    if command == "status":
        cmd_status(flags)
    elif command == "discover-openrouter":
        cmd_discover_openrouter(flags)
    elif command == "validate-prompt":
        cmd_validate_prompt(flags)
    elif command == "sanitize-svg":
        cmd_sanitize_svg(flags)
    elif command == "retheme-svg":
        cmd_retheme_svg(flags)
    elif command == "write-brief":
        cmd_write_brief(flags)
    elif command == "read-brief":
        cmd_read_brief(flags)
    elif command == "generate":
        cmd_generate(flags)
    elif command == "batch-generate":
        cmd_batch_generate(flags)
    elif command in (None, "help"):
        print(RUNTIME_USAGE)
    else:
        raise UserError(f'Unknown command "{command}".\n\n{RUNTIME_USAGE}')


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except UserError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
