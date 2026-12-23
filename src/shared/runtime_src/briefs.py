"""Companion Markdown brief formatting, YAML escaping, and schema 0/1 parsing."""

from typing import Any

from .constants import (
    ANSI_ESCAPE_RE,
    BACKTICK_RUN_RE,
    BRIEF_OPTION_KEYS,
    BRIEF_SCHEMA_VERSION,
    BRIEF_TOP_LEVEL_KEYS,
    CTRL_CHARS_RE,
    DRIVE_PREFIX_RE,
    FENCE_LINE_RE,
    HTML_TAG_START_RE,
    INLINE_CODE_RE,
    PATH_SEP_RE,
    SUPPORTED_BRIEF_SCHEMAS,
    UNICODE_LINE_SEP_RE,
    UNSAFE_BASENAME_CHARS_RE,
    UserError,
)
from .http_client import _redact_secrets


def _clean_md_cell(value):
    """Format a scalar value safely for single-line Markdown table cells."""
    text = ANSI_ESCAPE_RE.sub("", str(value))
    text = CTRL_CHARS_RE.sub(" ", text)
    return text.replace("|", "/").strip()


_clean_cell = _clean_md_cell


def _sanitize_basename_list(items):
    """Extract unique bare filenames from path strings while stripping directory segments."""
    if not isinstance(items, list):
        return []
    cleaned = []
    seen = set()
    for raw in items:
        if raw is None:
            continue
        text = ANSI_ESCAPE_RE.sub("", str(raw))
        text = CTRL_CHARS_RE.sub("", text)
        text = UNICODE_LINE_SEP_RE.sub("", text).strip()
        if not text:
            continue
        text = DRIVE_PREFIX_RE.sub("", text)
        name = PATH_SEP_RE.split(text.rstrip("\\/"))[-1].strip()
        name = UNSAFE_BASENAME_CHARS_RE.sub("", name).strip()
        if not name or name in (".", "..") or name in seen:
            continue
        seen.add(name)
        cleaned.append(name)
    return cleaned


def _fence_for_text(text):
    """Return a backtick fence strictly longer than any backtick run inside text."""
    if "`" not in text:
        return "```"
    runs = BACKTICK_RUN_RE.findall(text)
    longest = max((len(r) for r in runs), default=0)
    return "`" * max(3, longest + 1)


def _escape_inline_code(value):
    """Wrap scalar text in a Markdown inline code span that cannot break out."""
    text = _clean_md_cell(value)
    if "`" not in text:
        if text.startswith(" ") and text.endswith(" "):
            return f"` {text} `"
        return f"`{text}`"
    runs = BACKTICK_RUN_RE.findall(text)
    delim = "`" * (max((len(r) for r in runs), default=0) + 1)
    if text.startswith("`") or text.endswith("`") or (text.startswith(" ") and text.endswith(" ")):
        return f"{delim} {text} {delim}"
    return f"{delim}{text}{delim}"


def _neutralize_html(text):
    """Escape HTML-like tag starts unconditionally so injected markup cannot execute in viewers."""
    if "<" not in text:
        return text
    return HTML_TAG_START_RE.sub(r"&lt;\1", text)


def _is_closing_fence(stripped: str, fence_str: str) -> bool:
    """Return True if stripped closes an open CommonMark code fence of length >= opening."""
    return bool(fence_str) and len(stripped) >= len(fence_str) and set(stripped) == {fence_str[0]}


def _neutralize_prose_block(text: str) -> str:
    """Neutralize HTML, demote colliding ##/### headings outside fences, and close dangling fences."""
    safe = _neutralize_html(text)
    out_lines: list[str] = []
    in_fence = False
    fence_str = ""
    for line in safe.splitlines():
        stripped = line.strip()
        if not in_fence:
            fm = FENCE_LINE_RE.match(stripped) if stripped.startswith(("```", "~~~")) else None
            if fm:
                in_fence = True
                fence_str = fm.group(1)
                out_lines.append(line)
                continue
            if line.startswith("## ") or line.startswith("### "):
                out_lines.append(f"#### {line.lstrip('#').lstrip()}")
                continue
        elif _is_closing_fence(stripped, fence_str):
            in_fence = False
            fence_str = ""
        out_lines.append(line)
    if in_fence:
        out_lines.append(fence_str)
    return "\n".join(out_lines)


def _clean_yaml_scalar(value):
    """Sanitize a scalar value for single-line YAML frontmatter without mangling pipes."""
    text = ANSI_ESCAPE_RE.sub("", str(value))
    text = UNICODE_LINE_SEP_RE.sub(" ", text)
    return CTRL_CHARS_RE.sub(" ", text).strip()


def _yaml_double_quoted(value):
    """Emit a safe double-quoted YAML scalar using stdlib JSON encoding."""
    import json

    return json.dumps(_clean_yaml_scalar(value), ensure_ascii=False)


def _extract_brief_field(payload, parameters, key):
    """Read a structured brief metadata field from payload or parameters dict."""
    val = payload.get(key)
    if val is None or val == "":
        val = parameters.get(key)
    if val is None or val == "":
        return None
    return _clean_yaml_scalar(_redact_secrets(val))


def format_brief_markdown(payload, style_config=None):
    """Render a structured companion Markdown brief (schema 1) from a validated JSON payload."""
    if not isinstance(payload, dict):
        raise UserError("Brief payload must be a JSON object.")

    style = (
        _clean_yaml_scalar(_redact_secrets(payload.get("style") or (style_config or {}).get("name") or "visualkan"))
        or "visualkan"
    )
    from datetime import datetime, timezone

    created_at = (
        _clean_yaml_scalar(
            _redact_secrets(
                payload.get("created_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            )
        )
        or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    agent_harness = _clean_yaml_scalar(_redact_secrets(payload.get("agent_harness") or "unknown")) or "unknown"
    llm_model = _clean_yaml_scalar(_redact_secrets(payload.get("llm_model") or "unknown")) or "unknown"
    route = _clean_yaml_scalar(_redact_secrets(payload.get("route") or "unknown")) or "unknown"
    provider = _clean_yaml_scalar(_redact_secrets(payload.get("provider") or "none")) or "none"
    image_model = _clean_yaml_scalar(_redact_secrets(payload.get("image_model") or "unknown")) or "unknown"

    outputs = _sanitize_basename_list(payload.get("outputs"))
    raw_context = payload.get("context")
    context: dict[str, Any] = raw_context if isinstance(raw_context, dict) else {}
    user_prompt = _redact_secrets(str(context.get("user_prompt") or payload.get("user_prompt") or "").strip())
    context_notes = _redact_secrets(str(context.get("notes") or "").strip())
    context_files = _sanitize_basename_list(
        context.get("files") if "files" in context else payload.get("context_files")
    )
    parameters: dict[str, Any] = (
        payload["parameters"] if isinstance(payload.get("parameters"), dict) else {}
    )
    spec = _redact_secrets(str(payload.get("spec") or "").strip())

    raw_prompts = payload.get("final_prompts")
    final_prompts: list[str] = []
    if isinstance(raw_prompts, list):
        final_prompts = [
            _redact_secrets(str(p).strip())
            for p in raw_prompts
            if isinstance(p, str) and p.strip()
        ]
    elif isinstance(payload.get("final_prompt"), str) and payload["final_prompt"].strip():
        final_prompts = [_redact_secrets(payload["final_prompt"].strip())]

    if not (user_prompt or spec or final_prompts):
        raise UserError("Brief payload must include user_prompt, spec, or final_prompts.")

    raw_options_val = payload.get("options")
    raw_options: dict[str, Any] = raw_options_val if isinstance(raw_options_val, dict) else {}
    options: dict[str, str] = {}
    for opt_key in BRIEF_OPTION_KEYS:
        val = raw_options.get(opt_key)
        if val is None or val == "":
            val = _extract_brief_field(payload, parameters, opt_key)
        if val is not None and val != "":
            options[opt_key] = _clean_yaml_scalar(_redact_secrets(val))

    lines = [
        "---",
        f"brief_schema: {_yaml_double_quoted(BRIEF_SCHEMA_VERSION)}",
        f"created_at: {_yaml_double_quoted(created_at)}",
        f"style: {_yaml_double_quoted(style)}",
        f"agent_harness: {_yaml_double_quoted(agent_harness)}",
        f"llm_model: {_yaml_double_quoted(llm_model)}",
        f"route: {_yaml_double_quoted(route)}",
        f"provider: {_yaml_double_quoted(provider)}",
        f"image_model: {_yaml_double_quoted(image_model)}",
    ]
    for top_key in BRIEF_TOP_LEVEL_KEYS:
        top_val = _extract_brief_field(payload, parameters, top_key)
        if top_val:
            lines.append(f"{top_key}: {_yaml_double_quoted(top_val)}")
    if options:
        lines.append("options:")
        for opt_key, opt_val in options.items():
            lines.append(f"  {opt_key}: {_yaml_double_quoted(opt_val)}")
    lines.extend(
        [
            "---",
            "",
            "# Visualkan run brief",
            "",
            "## Outputs",
            "",
        ]
    )
    if outputs:
        for name in outputs:
            lines.append(f"- {_escape_inline_code(name)}")
    else:
        lines.append("- None recorded")

    prompt_body = user_prompt or "(none)"
    prompt_fence = _fence_for_text(prompt_body)
    lines.extend(["", "## Context input", ""])
    lines.extend(["### User prompt", "", f"{prompt_fence}text", prompt_body, prompt_fence])
    if context_notes:
        lines.extend(["", "### Context notes", "", _neutralize_prose_block(context_notes)])
    lines.extend(["", "### Referenced files (names only)", ""])
    if context_files:
        for fname in context_files:
            lines.append(f"- {_escape_inline_code(fname)}")
    else:
        lines.append("- None")

    lines.extend(["", "## Parameters", ""])
    if parameters:
        lines.extend(["| Parameter | Value |", "| --- | --- |"])
        for key, val in parameters.items():
            lines.append(f"| {_escape_inline_code(key)} | {_escape_inline_code(_redact_secrets(val))} |")
    else:
        lines.append("None recorded.")

    safe_spec = _neutralize_prose_block(spec) if spec else "None recorded."
    lines.extend(["", "## Visual specification", "", safe_spec])

    if len(final_prompts) > 1:
        lines.extend(["", "## Final image prompts", ""])
        total = len(final_prompts)
        for idx, prompt_text in enumerate(final_prompts, start=1):
            frame_fence = _fence_for_text(prompt_text)
            lines.extend(
                [f"### Frame {idx} of {total}", "", f"{frame_fence}text", prompt_text, frame_fence, ""]
            )
    else:
        final_body = final_prompts[0] if final_prompts else "(none)"
        final_fence = _fence_for_text(final_body)
        lines.extend(["", "## Final image prompt", "", f"{final_fence}text"])
        lines.append(final_body)
        lines.extend([final_fence, ""])

    return "\n".join(lines).rstrip() + "\n"


def _parse_yaml_scalar(raw):
    """Parse a double-quoted JSON scalar, single-quoted string, or bare scalar."""
    text = raw.strip()
    if not text:
        return ""
    if text.startswith('"') and text.endswith('"'):
        import json

        try:
            decoded = json.loads(text)
            return decoded if isinstance(decoded, str) else str(decoded)
        except json.JSONDecodeError:
            return text[1:-1]
    if text.startswith("'") and text.endswith("'"):
        return text[1:-1].replace("''", "'")
    return text


def _extract_fenced_block(section_text):
    """Extract the first fenced code block body from Markdown text, supporting variable fence lengths."""
    lines = section_text.splitlines()
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        m = FENCE_LINE_RE.match(stripped) if stripped.startswith(("```", "~~~")) else None
        if m:
            fence = m.group(1)
            body_lines: list[str] = []
            i += 1
            while i < len(lines):
                if _is_closing_fence(lines[i].strip(), fence):
                    return "\n".join(body_lines).strip()
                body_lines.append(lines[i])
                i += 1
            return "\n".join(body_lines).strip()
        i += 1
    return ""


def _split_markdown_sections(body, level=2):
    """Split Markdown body by heading level (## or ###), ignoring headings inside fences."""
    marker = "#" * level + " "
    sections: dict[str, list[str]] = {}
    current_name: str | None = None
    in_fence = False
    fence_str = ""
    for line in body.splitlines():
        stripped = line.strip()
        if not in_fence:
            fm = FENCE_LINE_RE.match(stripped) if stripped.startswith(("```", "~~~")) else None
            if fm:
                in_fence = True
                fence_str = fm.group(1)
        elif _is_closing_fence(stripped, fence_str):
            in_fence = False
            fence_str = ""
        if not in_fence and line.startswith(marker) and not line.startswith("#" * (level + 1)):
            current_name = line[len(marker) :].strip()
            sections[current_name] = []
            continue
        if current_name is not None:
            sections[current_name].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def _strip_inline_code_cell(cell):
    text = cell.strip()
    if not text.startswith("`"):
        return text
    m = INLINE_CODE_RE.fullmatch(text)
    if m:
        return m.group(2).strip()
    return text


def _parse_bullet_code_items(text):
    items: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        val = _strip_inline_code_cell(stripped[2:].strip())
        if val and val.lower() not in ("none", "none recorded"):
            items.append(val)
    return items


def parse_brief_markdown(text):
    """Parse a Visualkan companion Markdown brief (legacy schema 0 or schema 1)."""
    if not isinstance(text, str) or not text.strip():
        raise UserError("Brief content is empty.")
    normalized = text.replace("\r\n", "\n").lstrip("\ufeff")
    if not normalized.startswith("---\n"):
        raise UserError("Brief is missing opening YAML frontmatter delimiter ('---').")

    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        if normalized.endswith("\n---"):
            end_idx = len(normalized) - 4
            body = ""
        else:
            raise UserError("Brief is missing closing YAML frontmatter delimiter ('---').")
    else:
        body = normalized[end_idx + 5 :]

    fm_text = normalized[4:end_idx]
    frontmatter: dict[str, Any] = {}
    in_options = False
    for line in fm_text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if in_options and line[0] in (" ", "\t") and ":" in line:
            opt_key, opt_val = line.strip().split(":", 1)
            frontmatter.setdefault("options", {})[opt_key.strip()] = _parse_yaml_scalar(opt_val)
            continue
        in_options = False
        if ":" not in line:
            continue
        key, raw_val = line.split(":", 1)
        clean_key = key.strip()
        if clean_key == "options" and not raw_val.strip():
            frontmatter["options"] = {}
            in_options = True
            continue
        frontmatter[clean_key] = _parse_yaml_scalar(raw_val)

    raw_schema = frontmatter.get("brief_schema")
    brief_schema = str(raw_schema).strip() if raw_schema is not None and str(raw_schema).strip() else "0"
    if brief_schema not in SUPPORTED_BRIEF_SCHEMAS:
        raise UserError(
            f'Unsupported brief_schema "{brief_schema}". Supported schemas: {", ".join(SUPPORTED_BRIEF_SCHEMAS)}.'
        )

    sections = _split_markdown_sections(body, level=2)
    outputs = _parse_bullet_code_items(sections.get("Outputs", ""))

    context_subs = _split_markdown_sections(sections.get("Context input", ""), level=3)
    user_prompt = _extract_fenced_block(context_subs.get("User prompt", ""))
    if user_prompt == "(none)":
        user_prompt = ""
    context_notes = context_subs.get("Context notes", "").strip()
    referenced_files = _parse_bullet_code_items(
        context_subs.get("Referenced files (names only)", "")
    )

    parameters: dict[str, str] = {}
    for line in sections.get("Parameters", "").splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cols = [c.strip() for c in stripped[1:-1].split("|")]
        if len(cols) != 2:
            continue
        if cols[0].lower() == "parameter" and cols[1].lower() == "value":
            continue
        if set(cols[0].replace("-", "").strip()) == set() and set(cols[1].replace("-", "").strip()) == set():
            continue
        parameters[_strip_inline_code_cell(cols[0])] = _strip_inline_code_cell(cols[1])

    spec = sections.get("Visual specification", "").strip()
    if spec == "None recorded.":
        spec = ""

    final_prompts: list[str] = []
    if "Final image prompts" in sections:
        frame_subs = _split_markdown_sections(sections["Final image prompts"], level=3)
        for frame_body in frame_subs.values():
            extracted = _extract_fenced_block(frame_body)
            if extracted and extracted != "(none)":
                final_prompts.append(extracted)
    elif "Final image prompt" in sections:
        extracted = _extract_fenced_block(sections["Final image prompt"])
        if extracted and extracted != "(none)":
            final_prompts.append(extracted)

    return {
        "untrusted_data": True,
        "brief_schema": brief_schema,
        "frontmatter": frontmatter,
        "outputs": outputs,
        "user_prompt": user_prompt,
        "context_notes": context_notes,
        "referenced_files": referenced_files,
        "parameters": parameters,
        "spec": spec,
        "final_prompts": final_prompts,
    }
