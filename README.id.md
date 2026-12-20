<!-- translated-from-commit: 403bbee -->
<div align="center">

# Visualkan

Ubah ide, konsep, topik, catatan, serta ringkasan laporan atau kode menjadi penjelasan visual yang jelas menggunakan skill agen AI.

[![CI](https://img.shields.io/github/actions/workflow/status/dapih/visualkan/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/dapih/visualkan/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/releases)
[![License](https://img.shields.io/github/license/dapih/visualkan?style=for-the-badge)](https://github.com/dapih/visualkan/blob/main/LICENSE)

[Mulai Cepat](docs/id/quick-start.md) · [Instalasi](docs/id/installation.md) · [Contoh](examples/README.md) · [Gaya](#pilih-gaya-yang-anda-butuhkan) · [Model](#model-yang-didukung) · [Panduan Pengguna](docs/user-guide.md) · [Parameter](docs/parameters.md)<br />
[Arsitektur](docs/architecture.md) · [Keamanan](docs/security.md) · [Pemecahan Masalah](docs/troubleshooting.md) · [FAQ](docs/faq.md) · [Kontribusi](CONTRIBUTING.md)<br />
[English](README.md) · **Bahasa Indonesia**

</div>

## Mengapa Visualkan

- **Tetap di alur kerja Anda.** Anda tidak perlu membuka aplikasi web terpisah atau memaksa konten masuk ke templat kaku. Visualkan membaca konten yang Anda bagikan di chat dan menyimpan hasil langsung ke folder proyek Anda.
- **Tinjau rencana sebelum membuat gambar.** Prompt sekali jalan sering menghasilkan tata letak padat dan label sulit dibaca. Visualkan menjalankan wawancara singkat dan menampilkan ringkasan konfirmasi berisi tata letak, kepadatan, dan jumlah panggilan API sebelum gambar dibuat.
- **Pasang hanya yang diperlukan.** Visualkan terdiri dari enam skill mandiri tanpa ketergantungan lintas skill. Anda bisa memasang satu gaya atau keenamnya, menggunakan alat gambar bawaan agen AI atau kunci API sendiri.

## Mulai cepat

### 1. Pasang skill Visualkan

Pasang keenam skill sekaligus:

```bash
npx skills add dapih/visualkan
```

Atau pasang satu skill saja:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```

Lihat [Pilih gaya yang Anda butuhkan](#pilih-gaya-yang-anda-butuhkan) untuk keenam skill.

### 2. Atur kunci API hanya jika diperlukan

Antigravity, Codex CLI, dan ChatGPT Desktop berjalan dalam Mode Otomatis tanpa kunci API atau Python. Claude Code, Cursor, dan OpenCode berjalan dalam Mode API yang membutuhkan Python 3.10+ dan salah satu variabel lingkungan `OPENAI_API_KEY`, `GEMINI_API_KEY`, atau `OPENROUTER_API_KEY`.

### 3. Jalankan visual pertama di chat

```text
/visualkan-whiteboard Jelaskan cara kerja DNS
```

Terima nilai default wawancara atau balas `use defaults`, setujui rencana konfirmasi, lalu buka file hasil:

```text
visualkan-output/whiteboard_20261212_011530.png
```

Lihat [Panduan mulai cepat](docs/id/quick-start.md) untuk langkah lengkap lima menit.

### 4. Mode Otomatis vs. Mode API

| Mode | Agen AI yang didukung | Persyaratan |
| --- | --- | --- |
| Auto Mode | Antigravity (CLI, Desktop, IDE), Codex CLI, ChatGPT Desktop | Siap pakai tanpa kunci API atau Python |
| API Mode | Claude Code, Cursor, OpenCode, dan agen tanpa model gambar bawaan | Python 3.10+, serta `OPENAI_API_KEY`, `GEMINI_API_KEY`, atau `OPENROUTER_API_KEY` |

## Pilih gaya yang Anda butuhkan

| Skill | Cocok untuk | Ukuran default | Opsi khusus | Contoh prompt |
| --- | --- | --- | --- | --- |
| `visualkan-whiteboard` | Papan ajar gambar tangan, curah gagasan, penjelasan santai | `1536x1024` | `theme`: `light`, `dark`; `progressive-build` | `/visualkan-whiteboard Jelaskan cara kerja DNS` |
| `visualkan-infographic` | Ringkasan padat teks, panduan langkah, lini masa, perbandingan | `1024x1536` | 10 `layout`, 8 `visual_style` + `custom`, `theme` | `/visualkan-infographic Bandingkan SQL dan NoSQL` |
| `visualkan-presentation` | Slide keynote dengan satu visual utama dan 3 sampai 4 poin | `1536x1024` | `simple` default; `theme`: `dark`, `light`, `auto`; `slide-deck` | `/visualkan-presentation Ringkas peluncuran Q3` |
| `visualkan-diagram` | Arsitektur teknis, alur, diagram sekuens/ER, konversi Mermaid | `1024x1024` | `theme`: `light`, `dark`; `progressive-build` | `/visualkan-diagram Gambar alur login OAuth2` |
| `visualkan-mindmap` | Peta pengetahuan radial (`colorful` atau `structured`) | `1536x1024` | `variant`, `theme`: `light`, `dark`; `progressive-build` | `/visualkan-mindmap Peta alat uji Python` |
| `visualkan-mockup` | Wireframe dan mockup hi-fi `mobile`, `tablet`, `tablet-landscape`, `desktop` | Sesuai perangkat | `device`, `platform`, `fidelity`, `theme`; `user-flow` | `/visualkan-mockup Dashboard admin desktop` |

<p align="center">
  <img src="assets/readme/pick-the-styles-you-need.jpg" width="100%" alt="Peta pikiran keenam skill Visualkan" />
</p>

## Cara kerja satu sesi

1. **Bagikan materi yang ingin divisualisasikan.** Ketik topik, tempel catatan/kode/Mermaid, atau minta agen AI membaca file ke chat terlebih dahulu.
2. **Wizard langkah demi langkah (Bagian 1).** Visualkan menanyakan opsi yang belum terjawab saja dalam 1 sampai 2 giliran singkat dengan default di urutan pertama. Balas `"use defaults"` atau `"yes"` untuk melewati ke analisis konten.
3. **Penyempurnaan adaptif (Bagian 2).** Jika perlu, jawab 1 sampai 3 pertanyaan terarah. Topik padat akan disarankan menjadi seri `multi-frame` 3 sampai 5 bingkai.
4. **Konfirmasi rencana.** Tinjau analisis konten, bagian, bahasa, kualitas, output, folder tujuan, rute, dan jumlah panggilan API sebelum prompt ditulis.
5. **Buat dan periksa.** Gambar dan brief `.md` opsional disimpan ke `visualkan-output/`. Pada agen berkemampuan visi, hasil diperiksa otomatis agar label akurat dan dapat diperbaiki per bagian.

<p align="center">
  <img src="assets/readme/how-it-works.jpg" width="100%" alt="Alur kerja Visualkan dari awal hingga pemeriksaan kualitas" />
</p>

## Contoh penggunaan

**Topik dasar:**

```text
/visualkan-whiteboard Jelaskan cara kerja DNS
```

**Mengisi opsi dengan bahasa alami:**

```text
/visualkan-whiteboard Buat whiteboard sketsa potret 3 bingkai tentang login OAuth2
```

**Mengonversi file Mermaid:**

```text
Baca docs/checkout-flow.mmd, lalu /visualkan-diagram ubah menjadi diagram rapi
```

Contoh ringkasan konfirmasi sebelum pembuatan gambar:

```text
Style: visualkan-diagram        Options: theme=light
Format: png                     Language: English
Size: 1024x1024                 Draw feel: polished
Density: moderate               Frames: 1
Output: image only
API calls: 0 (Auto Mode)        Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Checkout request flow from cart validation through payment confirmation.
Sections: 1. Cart Validation, 2. Inventory Hold, 3. Payment Gateway, 4. Order Confirmation, 5. Receipt Event
```

Lihat juga [galeri 14 contoh lengkap](examples/README.md).

## Pasang Visualkan

Lihat [agen AI yang didukung](docs/id/installation.md#agen-ai-yang-didukung) untuk instruksi rinci per alat.

<p align="center">
  <img src="assets/readme/installation.jpg" width="100%" alt="Panduan visual pemasangan Visualkan" />
</p>

### Opsi A: Pasang dari dalam agen AI

- **Claude Code:**

```text
/plugin marketplace add dapih/visualkan
/plugin install visualkan@visualkan
```

- **Antigravity:**

```bash
agy plugin install https://github.com/dapih/visualkan
```

- **Codex CLI dan ChatGPT Desktop:**

```text
$skill-installer Install skills from https://github.com/dapih/visualkan
```

- **Cursor, OpenCode, dan agen lain:**

```text
Install the Visualkan skills from dapih/visualkan by running: npx skills add dapih/visualkan
```

### Opsi B: Pasang dari terminal

Pasang keenam skill di folder proyek:

```bash
cd <path-to-your-project-root-directory>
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

### Opsi C: Salin folder secara manual

Salin folder `skills/visualkan-<style>/` ke direktori skill agen AI Anda (lihat [Panduan instalasi](docs/id/installation.md#agen-ai-yang-didukung)).

### Verifikasi pemasangan

Di Linux/macOS/WSL:

```bash
python3 "<skill-dir>/scripts/visualkan_runtime.py" status
```

Di Windows PowerShell:

```powershell
python "<skill-dir>\scripts\visualkan_runtime.py" status
```

## Siapkan pembuatan gambar

Visualkan mendukung dua mode pembuatan gambar.

<p align="center">
  <img src="assets/readme/set-up-image-generation.jpg" width="100%" alt="Diagram keputusan Auto Mode vs API Mode" />
</p>

### Opsi 1: Auto Mode (tanpa kunci API atau Python)

Antigravity, Codex CLI, dan ChatGPT Desktop menyediakan pembuatan gambar bawaan tanpa konfigurasi tambahan. Anda tetap dapat berpindah ke Mode API kapan saja jika Python 3.10+ dan kunci API sudah disiapkan.

### Opsi 2: API Mode (OpenAI, Gemini, atau OpenRouter)

Agen tanpa alat gambar bawaan memakai `scripts/visualkan_runtime.py` (Python 3.10+ pustaka standar saja):

- Windows PowerShell (sementara):

```powershell
$env:OPENAI_API_KEY = "sk-..."
```

- macOS (`~/.zshrc`):

```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
source ~/.zshrc
```

- Linux (`~/.bashrc`):

```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.bashrc
source ~/.bashrc
```

## Model yang didukung

### Pembuatan gambar standar (`png`)

| Penyedia | Variabel lingkungan | Model | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst`, `microsoft/mai-image-2.7` | `bytedance-seed/seedream-5-5` |

### Vektor statis (`svg` dalam mode `vector`)

| Penyedia | Variabel lingkungan | Model | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

Output GIF dan animasi GIF telah dihapus sejak `v0.1.7`. Untuk mengganti warna SVG tanpa biaya API, gunakan `retheme-svg` dengan preset tema bawaan di `references/themes/`.

### Override penyedia dan model default (opsional)

Gunakan `VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_PROVIDER`, dan `VISUALKAN_VECTOR_MODEL` (variabel lama `VISUALKAN_VECTOR_GIF_*` telah dihapus pada `v0.1.8`).

## Ruang lingkup dan batasan

- **Bagikan file di chat terlebih dahulu.** Skill hanya membaca konten percakapan dan file referensi internalnya.
- **Biaya per gambar pada API Mode.** Setiap panggilan API dihitung per gambar; konfirmasi langkah 4 selalu menampilkan jumlah panggilan sebelum eksekusi.
- **Pemeriksaan format ketat.** Runtime memeriksa magic bytes, menolak SVG/HTML sebagai PNG, dan menyaring SVG dengan `sanitize_svg`.
- **Tanpa penulisan konfigurasi permanen.** Visualkan tidak menulis file konfigurasi di direktori rumah atau mengubah profil shell Anda.

## Dokumentasi

| Panduan | Isi |
| --- | --- |
| [Mulai cepat](docs/id/quick-start.md) | Panduan 5 menit dari instalasi hingga gambar pertama |
| [Instalasi dan konfigurasi](docs/id/installation.md) | Perintah per agen AI, Python, kunci API, dan variabel override |
| [Galeri contoh](examples/README.md) | Empat belas contoh lengkap termasuk SVG dan dek 3 slide |
| [Panduan pengguna (EN)](docs/user-guide.md) | Enam gaya, wawancara, Mermaid, model, dan brief |
| [Referensi parameter (EN)](docs/parameters.md) | Daftar lengkap parameter bersama dan per skill |
| [Arsitektur (EN)](docs/architecture.md) | Alur build `src/` ke `skills/` dan kontrak runtime |
| [Keamanan (EN)](docs/security.md) | Model ancaman, endpoint HTTPS, SSRF, dan sanitasi SVG |
| [Pemecahan masalah (EN)](docs/troubleshooting.md) | Solusi kesalahan umum instalasi, Python, dan API |
| [FAQ (EN)](docs/faq.md) | Pertanyaan umum seputar Python, kunci API, dan privasi |
| [Kontribusi (EN)](CONTRIBUTING.md) | Aturan kontributor dan pemeriksaan lokal |
| [Changelog (EN)](CHANGELOG.md) | Riwayat rilis |

## Kontribusi dan dukungan

Laporkan bug atau usulan melalui [GitHub Issues](https://github.com/dapih/visualkan/issues). Edit selalu file sumber di `src/`, bukan `skills/`, lalu jalankan:

```bash
python scripts/build_skills.py
python scripts/build_skills.py --check
python -m pytest
```

Lihat [CONTRIBUTING.md](CONTRIBUTING.md), [docs/architecture.md](docs/architecture.md), dan [docs/releasing.md](docs/releasing.md).

## Kredit dan lisensi

Visualkan berawal dari fork skill `visual-explainer` karya Eric Blue dan dibangun ulang menjadi enam skill mandiri berlisensi MIT. Lihat [LICENSE](LICENSE).
