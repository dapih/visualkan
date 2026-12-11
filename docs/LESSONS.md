# Lessons learned

Concrete failure modes discovered in `current-repo/` and the August 2026 `skills.sh` security audits, paired with the structural checks that prevent each from recurring.

## 1. Windows CRLF drift on generated files
- **What happened**: Generating committed markdown files in Python with default text-mode newlines wrote CRLF on Windows while LF was expected in tests and POSIX environments, failing tests on fresh clones.
- **Structural fix**: Every generator script opens output files with `newline="\n"`, `.gitattributes` sets `* text=auto eol=lf`, and `scripts/build_skills.py --check` validates exact byte parity.

## 2. Forward-slash Anchor Sentence quoting
- **What happened**: Platforms hand skill directory paths with backslashes or trailing separators on Windows. A trailing backslash before a closing double quote breaks `bash` and `cmd.exe`.
- **Structural fix**: Every skill body carries an explicit forward-slash resolution rule asking the agent to resolve paths against its own skill directory using forward slashes and double quotes.

## 3. Gemini API key in URL query string
- **What happened**: Passing `GEMINI_API_KEY` via `?key=...` in the request URL exposes credentials in proxy logs, error traces, and telemetry.
- **Structural fix**: `runtime.py` sends Gemini credentials solely in the `x-goog-api-key` HTTP header, enforced by a unit test inspecting the outbound request URL and headers.

## 4. Unvalidated image download URLs and missing HTTP timeouts
- **What happened**: Calling `urllib.request.urlopen` on an API-returned URL without scheme validation accepts `file://` or `http://`, and calls without timeouts can hang indefinitely.
- **Structural fix**: `download_image` and HTTP helpers reject any non-`https://` URL or empty host and enforce explicit timeout constants (`GENERATE_TIMEOUT_SECONDS`, `DISCOVERY_TIMEOUT_SECONDS`), verified by unit tests.

## 5. Socket security audit `Anomaly` on provenance and external data transfer
- **What happened**: Socket flagged `visualkan` (`LOW`, Aug 23, 2026) because `visualkan.metadata.json` listed stale Node runtime metadata while `SKILL.md` invoked Python, and `SKILL.md` did not explicitly disclose external endpoints or OpenRouter intermediary routing.
- **Structural fix**: Removed legacy `*.metadata.json` sidecars, placed exact endpoint URLs and OpenRouter intermediary disclosures directly in every generated `SKILL.md`, and required explicit confirmation before any API call.

## 6. Snyk security audit `W011` on cross-skill untrusted input handoff
- **What happened**: Snyk flagged `visualkan-wizard` (`MEDIUM W011`, Aug 23, 2026) because user-supplied text and file paths crossed from `visualkan-wizard` into `visualkan` via `../visualkan/SKILL.md` and `VISUALKAN-WIZARD-RUN`.
- **Structural fix**: Retired `visualkan-wizard` entirely, enforced standalone single-skill directories with zero cross-skill reads, added explicit untrusted-input framing in `SKILL.md`, and verified zero cross-skill references in `tests/test_build_integrity.py`.

## 7. Over-broad export allowlists and stale prose-regex tests
- **What happened**: `export-allowlist.txt` included `skills/` wholesale, risking leakage of untracked skills from a dirty tree, while 1,050 lines of regex tests pinned exact prose wording rather than behavior.
- **Structural fix**: `scripts/build_skills.py --check` enforces exact directory membership under `skills/`, and `tests/` focuses on behavioral runtime logic, security guards, and build integrity.
