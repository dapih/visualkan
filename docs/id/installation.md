<!-- translated-from-commit: 71cf4ee -->
[Beranda](../../README.id.md) · [Mulai Cepat](quick-start.md) · **Instalasi** · [Contoh](../../examples/README.md) · [Panduan Pengguna (EN)](../user-guide.md) · [Parameter (EN)](../parameters.md) · [Pemecahan Masalah (EN)](../troubleshooting.md) · [FAQ (EN)](../faq.md) · [EN](../installation.md) | **ID**

# Instalasi dan konfigurasi

Pasang Visualkan ke agen AI Anda dan siapkan pembuatan gambar. Anda dapat memasang keenam skill sekaligus atau satu skill mandiri.

## Agen AI yang didukung

| Agen AI | Slug terminal (`-a`) | Folder skill proyek | Folder skill global |
|---|---|---|---|
| Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` |
| Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` |
| Gemini CLI (Enterprise / API key) | `gemini-cli` | `.agents/skills/` | `~/.gemini/skills/` |
| Codex CLI dan ChatGPT Desktop | `codex` | `.codex/skills/` | `~/.codex/skills/` |
| Cursor | `cursor` | `.cursor/skills/` | `~/.cursor/skills/` |
| OpenCode | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` |
| Pi (`pi-coding-agent`) | `pi` | `.pi/skills/` | `~/.pi/agent/skills/` |
| OpenClaw | `openclaw` | `skills/` | `~/.openclaw/skills/` |
| Hermes Agent | `hermes-agent` | `.agents/skills/` | `~/.hermes/skills/` |
| Windsurf | `windsurf` | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` |
| GitHub Copilot (VS Code) | `github-copilot` | `.github/skills/` | `~/.copilot/skills/` |

## Metode 1: Pasang dari dalam agen AI

### Claude Code

```text
/plugin marketplace add dapih/visualkan
/plugin install visualkan@visualkan
```

### Antigravity

```bash
agy plugin install https://github.com/dapih/visualkan
```

### Codex CLI dan ChatGPT Desktop

```text
$skill-installer Install skills from https://github.com/dapih/visualkan
```

Satu skill saja:

```text
$skill-installer Install skills/visualkan-whiteboard from https://github.com/dapih/visualkan
```

### Gemini CLI

Per 18 Juni 2026, Google menghentikan akses konsumen/individu untuk Gemini CLI dan mengarahkannya ke Antigravity CLI (`agy`). Pengguna Enterprise/Standard dan API key/Vertex AI tetap didukung.

```bash
gemini skills install https://github.com/dapih/visualkan.git
```

Satu skill saja:

```bash
gemini skills install https://github.com/dapih/visualkan.git --path skills/visualkan-whiteboard
```

Muat ulang di dalam sesi Gemini CLI:

```text
/skills reload
/skills list
```

### Cursor, OpenCode, dan agen lain

```text
Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
```

Satu skill saja:

```text
Install visualkan-whiteboard by running: npx skills add dapih/visualkan -s visualkan-whiteboard
```

## Metode 2: Pasang dari terminal

Pasang keenam skill:

```bash
npx skills add dapih/visualkan
```

Pasang satu skill:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```

Pasang secara global:

```bash
npx skills add dapih/visualkan -g
```

Targetkan agen tertentu atau kunci versi rilis:

```bash
npx skills add dapih/visualkan -a claude-code
npx skills add dapih/visualkan#v0.2.1
```

Perbarui pemasangan yang sudah ada:

```bash
npx skills update
```

## Metode 3: Salin folder secara manual

Salin folder `skills/visualkan-<style>/` dari `https://github.com/dapih/visualkan` ke folder skill proyek atau global dari tabel di atas. Pastikan `SKILL.md`, `references/`, `agents/`, dan `scripts/` tetap berada dalam satu folder.

## Pengaturan pembuatan gambar

### Auto Mode (tanpa kunci API atau Python)

Antigravity, Codex CLI, ChatGPT Desktop, dan Gemini CLI enterprise/API key mendukung pembuatan gambar bawaan tanpa kunci API atau Python.

### API Mode (OpenAI, Gemini, atau OpenRouter)

#### Langkah 1: Periksa Python 3.10+

```bash
python3 --version
```

Di Windows PowerShell, gunakan `python --version` atau `py -3 --version` (unduh dari [python.org/downloads](https://www.python.org/downloads/) jika belum terpasang).

#### Langkah 2: Buat kunci API

- **OpenAI (`OPENAI_API_KEY`)**: [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- **Google Gemini (`GEMINI_API_KEY`)**: [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
- **OpenRouter (`OPENROUTER_API_KEY`)**: [openrouter.ai/keys](https://openrouter.ai/keys)

#### Langkah 3: Simpan kunci API di variabel lingkungan

Windows PowerShell (sesi saat ini):

```powershell
$env:OPENAI_API_KEY = "sk-..."
```

Windows Command Prompt (sesi saat ini):

```cmd
set OPENAI_API_KEY=sk-...
```

macOS (sesi saat ini):

```bash
export OPENAI_API_KEY="sk-..."
```

macOS permanen (`~/.zshrc`):

```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
```

Muat ulang shell macOS:

```bash
source ~/.zshrc
```

Linux (sesi saat ini):

```bash
export OPENAI_API_KEY="sk-..."
```

Linux permanen (`~/.bashrc`):

```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
```

Muat ulang shell Linux:

```bash
source ~/.bashrc
```

#### Langkah 4: Override penyedia dan model default (opsional)

Visualkan tidak pernah menulis file konfigurasi permanen. Gunakan variabel lingkungan baca-saja berikut (variabel lama `VISUALKAN_VECTOR_GIF_*` telah dihapus pada `v0.1.8`):

| Variabel lingkungan | Format | Fungsi | Nilai valid |
|---|---|---|---|
| `VISUALKAN_STANDARD_PROVIDER` | `png` | Penyedia default | `openai`, `gemini`, `openrouter` |
| `VISUALKAN_STANDARD_MODEL` | `png` | Model default | Model `png` kurasi atau slug `provider/model` OpenRouter |
| `VISUALKAN_VECTOR_PROVIDER` | `svg` | Penyedia default | `openai`, `gemini`, `openrouter` |
| `VISUALKAN_VECTOR_MODEL` | `svg` | Model default | Model `vector` kurasi |

Contoh A — PowerShell (`png` via OpenRouter FLUX 3.1 Image):

```powershell
$env:VISUALKAN_STANDARD_PROVIDER = "openrouter"
$env:VISUALKAN_STANDARD_MODEL = "black-forest-labs/flux-3-1-image"
```

Contoh A — macOS (`~/.zshrc`):

```bash
echo 'export VISUALKAN_STANDARD_PROVIDER="openrouter"' >> ~/.zshrc
echo 'export VISUALKAN_STANDARD_MODEL="black-forest-labs/flux-3-1-image"' >> ~/.zshrc
source ~/.zshrc
```

Contoh A — Linux (`~/.bashrc`):

```bash
echo 'export VISUALKAN_STANDARD_PROVIDER="openrouter"' >> ~/.bashrc
echo 'export VISUALKAN_STANDARD_MODEL="black-forest-labs/flux-3-1-image"' >> ~/.bashrc
source ~/.bashrc
```

Contoh B — PowerShell (`svg` via OpenRouter Recraft V4.1 Vector):

```powershell
$env:VISUALKAN_VECTOR_PROVIDER = "openrouter"
$env:VISUALKAN_VECTOR_MODEL = "recraft/recraft-v4.1-vector"
```

Contoh B — macOS (`~/.zshrc`):

```bash
echo 'export VISUALKAN_VECTOR_PROVIDER="openrouter"' >> ~/.zshrc
echo 'export VISUALKAN_VECTOR_MODEL="recraft/recraft-v4.1-vector"' >> ~/.zshrc
source ~/.zshrc
```

Contoh B — Linux (`~/.bashrc`):

```bash
echo 'export VISUALKAN_VECTOR_PROVIDER="openrouter"' >> ~/.bashrc
echo 'export VISUALKAN_VECTOR_MODEL="recraft/recraft-v4.1-vector"' >> ~/.bashrc
source ~/.bashrc
```
