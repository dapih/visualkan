<!-- translated-from-commit: 360e79e -->
[Beranda](../../README.id.md) · [Mulai Cepat](quick-start.md) · [Instalasi](installation.md) · [Contoh](../../examples/README.id.md) · **Panduan Pengguna** · [Parameter](parameters.md) · [Pemecahan Masalah](troubleshooting.md) · [FAQ](faq.md) · [EN](../user-guide.md) | **ID**

# Panduan pengguna

Pelajari cara memilih gaya, menyesuaikan opsi dengan bahasa alami, mengonversi file dan diagram Mermaid, memilih model gambar, serta mengelola file keluaran.

## Memilih skill yang tepat

Setiap gaya Visualkan adalah skill mandiri. Lihat [tabel perbandingan gaya di README.id.md](../../README.id.md#pilih-gaya-yang-anda-butuhkan) untuk ukuran dan opsi default, atau langsung gunakan skill yang sesuai:

- `/visualkan-whiteboard`. Papan ajar gambar tangan, curah gagasan, dan penjelasan santai (`progressive-build`).
- `/visualkan-infographic`. Laporan padat teks, 10 tata letak x 8 gaya visual + `custom`, `theme` (`progressive-build`).
- `/visualkan-presentation`. Slide keynote yang dirancang untuk dipindai dalam 3 detik (default `simple`, `slide-deck`).
- `/visualkan-diagram`. Arsitektur teknis, sekuens, alur ER/state, dan konversi Mermaid (`theme`, `progressive-build`).
- `/visualkan-mindmap`. Peta pengetahuan radial `colorful` atau `structured` bergaya XMind (`theme`, `progressive-build`).
- `/visualkan-mockup`. Wireframe dan layar hi-fi `mobile`, `tablet`, `tablet-landscape`, serta `desktop` (`platform`, `fidelity`, `theme`, `user-flow`).

Setiap skill juga mendukung:

- **Bahasa keluaran.** Atur bahasa label di dalam gambar dengan bahasa alami, misalnya `"English labels"` dari catatan berbahasa Indonesia. Secara default, label mengikuti bahasa percakapan Anda.
- **Mode `multi-frame` sesuai gaya:**
  - `progressive-build` (`whiteboard`, `infographic`, `diagram`, `mindmap`). Membangun visual secara bertahap dalam 3 sampai 5 bingkai dari konsep inti hingga gambaran lengkap.
  - `slide-deck` (`presentation`). Menghasilkan 3 sampai 5 slide naratif dengan tema, palet, dan tipografi seragam sementara setiap bingkai memiliki visual sendiri.
  - `user-flow` (`mockup`). Menghasilkan 3 sampai 5 layar terhubung di dalam bingkai perangkat, tingkat detail, tema, dan navigasi yang sama.

Lihat [Referensi parameter](parameters.md) untuk daftar lengkap parameter bersama dan khusus per skill.

## Menggunakan mode API dan model gambar tertentu

Visualkan tidak pernah berpindah diam-diam antara Auto Mode dan API Mode, antarpenyedia, atau ke model cadangan.

Contoh 1 (Berpindah dari Auto Mode ke API Mode):

```text
/visualkan-infographic Use API Mode to summarize latest stock market news in Indonesia for last 6 months.
```

Agen menjalankan API Mode dengan penyedia dan model default yang telah diatur. Frasa eksplisit `"Use API Mode"` hanya diperlukan pada agen Auto Mode (Antigravity, Codex CLI, ChatGPT Desktop). Agen tanpa alat gambar bawaan (Claude Code, Cursor, OpenCode, Pi) sudah berjalan dalam API Mode secara default. Jika kunci API atau Python 3.11+ belum tersedia saat Anda meminta API Mode, agen berhenti sejenak, menampilkan langkah pengaturan yang kurang, dan membiarkan Anda menambahkan kunci atau mengembalikan sesi tersebut ke Auto Mode. Sebaliknya, jika Anda meminta `"Auto Mode"` pada agen khusus API seperti Claude Code, agen menjelaskan bahwa alat gambar bawaan tidak tersedia dan menawarkan API Mode (atau SVG buatan LLM bila didukung) tanpa menagih kunci API secara diam-diam.

Contoh 2 (Memilih penyedia):

```text
/visualkan-whiteboard Explain GHG Protocol Standards using provider=openai
```

Agen menjalankan API Mode dengan OpenAI dan model default-nya (`gpt-image-2.6-sunburst`) tanpa perlu menulis `"use API mode"` di prompt. Jika `OPENAI_API_KEY` belum diatur, agen melaporkan kunci yang hilang dan menampilkan penyedia API lain yang tersedia (atau Auto Mode bila didukung) alih-alih berpindah otomatis.

Contoh 3 (Memilih model OpenRouter, pemeriksaan awalan, dan salah ketik):

```text
/visualkan-diagram Show me the structure of US Federal Government with provider=openrouter and model=black-forest-labs/flux-3-1-image
```

Agen menjalankan API Mode memakai `black-forest-labs/flux-3-1-image` di OpenRouter. Untuk OpenRouter, Visualkan mengharuskan slug `provider/model`. Jika Anda menulis ID tanpa awalan atau nama ramah seperti `model=gemini-nano-banana-3` atau `"Google Nano Banana 3"`, agen menyelesaikannya menjadi `google/gemini-nano-banana-3` dan meminta konfirmasi slug tersebut pada Langkah 4. Jika Anda salah ketik (`gmni-nano-banan-3`) atau meminta model yang tidak tersedia (`gemini-nano-banana-5`), Visualkan menolaknya sebelum membuat gambar, memeriksa `discover-openrouter` untuk `png`, dan menampilkan saran `"Did you mean"` atau nilai default tanpa menebak diam-diam.

Contoh 4 (Meminta model lama atau model spesifik saat di Auto Mode):

```text
/visualkan-mockup Use Nano Banana 2.1 to create a mobile app UI for a personal habit tracker with 3 main habit tracking screens.
```

Alat bawaan Auto Mode selalu menjalankan model bawaan terbaru milik agen (misalnya `Nano Banana 3` di Antigravity) dan tidak dapat mengunci model lama. Permintaan `Nano Banana 2.1` atau `gemini-nano-banana-2.1` memicu resolusi API Mode alih-alih jatuh diam-diam ke Auto Mode. Agen memeriksa `GEMINI_API_KEY` lebih dulu, lalu memeriksa OpenRouter (termasuk `discover-openrouter` langsung untuk `png`) jika `OPENROUTER_API_KEY` tersedia, dan meminta persetujuan eksplisit bila ditemukan di sana. Jika tidak ada kunci yang aktif atau model tidak tersedia, agen menjelaskan alasannya dan membiarkan Anda menambahkan kunci, memilih model yang tersedia, atau secara eksplisit memilih model terbaru Auto Mode.

## Cara kerja wawancara dan pengisian awal

Visualkan tidak memakai flag perintah seperti `--style` atau `--draw-level`. Jelaskan keinginan Anda dengan bahasa alami atau sintaks singkat `option=value`, lalu skill mengisi pengaturan tersebut lebih dulu dan hanya menanyakan bagian yang belum terjawab. Lihat [Referensi parameter](parameters.md) untuk daftar sintaks singkat.

Contoh:

```text
/visualkan-whiteboard Make a rough sketch portrait whiteboard in 3 frames explaining OAuth2 login
```

```text
/visualkan-mindmap Create a structured XMind-style map of our Q3 product roadmap with detailed density
```

```text
/visualkan-mockup Hi-fi dark-mode desktop admin dashboard with sidebar navigation, search bar, 4 metric cards, and an orders table
```

```text
/visualkan-infographic Compare SQL and NoSQL side-by-side across five criteria
```

### Jalur cepat dan gerbang konfirmasi

1. **Bagian 1 (Pengaturan wizard).** Mengisi awal opsi gaya (`device`, `variant`, `theme`, `fidelity`, `layout`), bahasa keluaran, format keluaran (`image only` atau `image + markdown brief`), serta rute pembuatan dari prompt Anda, lalu menanyakan item yang belum terjawab saja dalam 1 sampai 2 giliran tenang (maksimal 3 pertanyaan per giliran, dengan default di urutan pertama). Balas `"use defaults"` di giliran mana pun untuk melompati sisa Bagian 1 dan Bagian 2 bila materi Anda sudah memenuhi batas kepadatan.
2. **Bagian 2 (Curah gagasan adaptif).** Bila diperlukan, skill mengajukan 1 sampai 3 pertanyaan terarah beserta rekomendasi (menjaga total wawancara tetap dalam 1 sampai 3 giliran) dan memeriksa batas kepadatan tanpa mengarang isi pengisi. `simple` membutuhkan 3 bagian, `moderate` 5 bagian, dan `detailed` 8 bagian. Saat materi terlalu padat untuk satu gambar yang terbaca, seperti infografik `detailed` satu bingkai atau presentasi dengan 6+ poin, skill merekomendasikan mode `multi-frame`.
3. **Analisis Konten dan Gerbang Konfirmasi Langkah 4.** Skill membaca `references/style-template.md`, menyusun Analisis Konten 7 bidang yang memisahkan klaim terverifikasi, teks contoh, dan aksen penghubung, lalu menampilkan ringkasan konfirmasi. Ringkasan tersebut mencantumkan `Variant` atau `Device`, `Output`, dan jumlah pasti `API calls` (`3 to 5` panggilan untuk `multi-frame`) sebelum prompt 300+ kata dibangun atau alat gambar dijalankan.
4. **Pemeriksaan visual pascapembuatan (Langkah 7b).** Pada agen AI berkemampuan visi, Visualkan memeriksa gambar yang tersimpan terhadap Analisis Konten untuk mencari label rusak atau bagian yang hilang. Bila subagen didukung, pemeriksaan ini dapat didelegasikan ke subagen visi baca-saja agar token gambar resolusi tinggi tidak memenuhi percakapan utama. Perbaikan terlokalisasi mengikuti `references/post-edit-guide.md` v2 (termasuk penyuntingan XML SVG dengan `sanitize-svg`, penggantian palet `retheme-svg` tanpa API memakai preset di `references/themes/`, 6 micro-prompt tertarget, dan pencatatan penolakan opsional `PROMPTS.md`).

## Bekerja dengan dokumen, basis kode, dan diagram Mermaid

Skill Visualkan hanya membaca konten yang sudah dibagikan di percakapan. Bila Anda ingin memvisualisasikan file atau modul kode, minta agen AI membaca atau merangkumnya ke chat terlebih dahulu sebelum menjalankan skill Visualkan.

### Dokumen dan PRD yang sudah ada

Minta agen AI membaca dokumen lebih dulu, lalu panggil skill gaya yang diinginkan:

```text
Read docs/api-spec.md, then /visualkan-diagram the request lifecycle and auth flow
```

```text
Review our meeting notes in notes/retro.md and /visualkan-whiteboard a sketch summary of key action items
```

### Arsitektur basis kode

Minta agen AI memeriksa modul yang relevan terlebih dahulu tanpa membaca file `.env`, token, atau kunci privat, lalu visualisasikan ringkasannya:

```text
Inspect src/auth/ and src/api/ and summarize the module boundaries and data flow, then /visualkan-diagram that architecture
```

### Diagram Mermaid

Tempelkan kode Mermaid langsung ke chat, atau minta agen AI membaca file `.mmd` atau `.md` terlebih dahulu sebelum memanggil skill. Visualkan mengenali sintaks Mermaid secara otomatis (`flowchart`, `graph`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `mindmap`, `timeline`):

- Mempertahankan setiap label simpul dan panah kata demi kata.
- Menghapus komentar `%%` serta direktif `classDef` atau `style`, dan mengubah tag `<br/>` menjadi baris baru.
- Menentukan orientasi secara otomatis (`LR`, `RL`, atau 4+ aktor sekuens memilih `1536x1024`; `TD` atau `TB` tinggi memilih `1024x1536`).

```text
Read docs/checkout-flow.mmd, then /visualkan-diagram convert it into a polished diagram
```

## Mode pembuatan, format, dan model

### Format keluaran

Setiap skill menanyakan format keluaran pada Bagian 1:

- `png` (default). Gambar raster standar (mode `standard`).
- `svg`. File XML vektor statis (mode `vector`).

Keluaran animated GIF dan static GIF telah dihapus sejak `v0.1.7`.

### Auto Mode vs. API Mode

- **Auto Mode (Antigravity, Codex CLI, ChatGPT Desktop, dan Gemini CLI enterprise/API key).** Memakai alat gambar bawaan agen AI (`generate_image`, `image_generation`, atau subagen `image-generator`) dan menjalankan panggilan `multi-frame` secara paralel bila didukung. Tidak membutuhkan pemilihan model, kunci API, atau Python. Untuk berpindah ke API Mode pada satu sesi, pasang Python 3.11+, atur kunci API penyedia, lalu tentukan rute atau model pada prompt, Bagian 1, atau Langkah 4. Jika Anda memilih `svg` di Auto Mode, skill memberi peringatan bahwa alat bawaan umumnya mengembalikan PNG atau WebP lalu menawarkan API Mode, SVG buatan LLM, atau `png`.
- **API Mode (Claude Code, OpenCode, Cursor, Pi, dan agen AI lain).** Berjalan otomatis bila agen tidak memiliki alat gambar bawaan, atau atas permintaan pada agen Auto Mode. Mode ini memanggil `scripts/visualkan_runtime.py` (`status --mode <standard|vector>`), membaca perintah pengaturan dan pencarian dari `references/api-models.md`, serta menghubungi penyedia Anda (`generate` untuk bingkai tunggal atau `batch-generate` untuk eksekusi `multi-frame` paralel). Tambahkan `--ref <path>` yang dapat diulang (PNG/JPEG/WEBP) atau `--anchor-first` (batch `png`) untuk menjaga konsistensi visual antarbingkai lewat OpenAI `POST /v1/images/edits`, Gemini `inlineData`, atau OpenRouter `input_references`.
- **SVG buatan LLM.** Untuk `diagram`, mindmap `structured`, dan wireframe `mockup` saat `svg` dipilih, agen AI dapat menulis SVG deterministik langsung dan menyimpannya lewat `visualkan_runtime.py sanitize-svg` agar label tepat tanpa biaya API.

### Model pembuatan gambar standar (`png` pada mode `standard`)

| Penyedia | Variabel lingkungan | Model | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3`, `gemini-nano-banana-2.1` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `bytedance-seed/seedream-5-5`, `black-forest-labs/flux-3-1-image`, `recraft/recraft-v4.1-flash-v2`, `recraft/recraft-v4.1-vector`, `sourceful/riverflow-v2.6-pro`, `qwen/qwen-image-2.1-pro`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst`, `microsoft/mai-image-2.7` | `bytedance-seed/seedream-5-5` |

### Pencarian model langsung OpenRouter (khusus `png`)

Saat Anda memilih OpenRouter untuk gambar standar `png`, Visualkan menanyakan apakah Anda ingin melihat opsi model lain. Jika disetujui, Visualkan mengambil katalog model gambar langsung dari OpenRouter dan menampilkan tabel berisi Model ID, Penyedia, Tanggal rilis, dan Harga.

Setelah Anda memilih model, Visualkan menanyakan apakah model itu akan dijadikan default. Jika ya, Visualkan menampilkan perintah variabel lingkungan baca-saja (`VISUALKAN_STANDARD_PROVIDER` dan `VISUALKAN_STANDARD_MODEL`) untuk Windows, macOS, atau Linux agar Anda atur sendiri. Visualkan tidak pernah mengubah file konfigurasi atau profil shell.

### Vektor statis (`svg` pada mode `vector`)

| Penyedia | Variabel lingkungan | Model | Default |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare` | `gpt-image-2.6-sunburst` |
| Gemini | `GEMINI_API_KEY` | `gemini-nano-banana-3` | `gemini-nano-banana-3` |
| OpenRouter | `OPENROUTER_API_KEY` | `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, `openai/gpt-image-2.6-sunburst` | `recraft/recraft-v4.1-vector` |

> [!NOTE]
> Pencarian langsung OpenRouter dinonaktifkan untuk mode `vector`. Variabel lingkungan `VISUALKAN_VECTOR_PROVIDER` dan `VISUALKAN_VECTOR_MODEL` berlaku untuk mode `vector` (`svg`). Variabel lama `VISUALKAN_VECTOR_GIF_*` telah dihapus pada `v0.1.8`.

## File keluaran dan kontrol biaya

### Lokasi penyimpanan gambar

Gambar disimpan ke `visualkan-output/` di dalam proyek atau ruang kerja aktif Anda. Bila tidak ada ruang kerja yang terbuka, Visualkan meminta folder keluaran pilihan dan izin Anda sebelum membuat gambar, dengan saran `./visualkan-output/` atau `~/visualkan-output/`.

Nama file mengikuti pola `<prefix>_<yyyymmdd>_<hhmmss>.<ext>`, misalnya `whiteboard_20261212_011530.png`. Saat dibuat dengan `--frame XofY`, nama menyertakan `_f<X>of<Y>`, misalnya `presentation_20261212_011530_f2of4.png`, sehingga percobaan ulang bingkai tunggal dan eksekusi multi-frame berbagi satu timestamp dan tetap berurutan. Akhiran angka (`_2`, `_3`) ditambahkan jika dua keluaran disimpan pada detik yang sama.

Saat Anda memilih `image + markdown brief`, Visualkan menulis satu file `<prefix>_<yyyymmdd>_<hhmmss>.md` per sesi di folder yang sama dan menautkan setiap nama file `_fXofY` pada sesi multi-frame. Brief menyimpan metadata (`created_at`, `style`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`) dalam YAML frontmatter bertanda kutip ganda, serta menyimpan daftar keluaran, prompt Anda, nama file referensi saja, tabel parameter, spesifikasi visual, dan prompt gambar akhir pada isi Markdown. Memakai `--timestamp` bersama menjaga bingkai dan brief tetap selaras, dan `write-brief` menegakkan pembuatan eksklusif `"xb"` serta daftar file basename saja bila Python 3.11+ tersedia, lalu beralih ke `Write` bawaan pada Auto Mode bila Python tidak terpasang.

Runtime menjalankan `validate-prompt` sebelum menghubungi API, memeriksa magic bytes dan header markup (mengupas komentar XML awal hingga 8 KB) sebelum menyimpan, menolak byte SVG/HTML untuk `png`, dan berhenti alih-alih menulis file berlabel salah.

### Catatan biaya dan privasi

- **Auto Mode.** Memakai langganan agen AI Anda tanpa biaya API tambahan.
- **API Mode.** Menagih per panggilan gambar di akun penyedia Anda. Sesi `multi-frame` membuat satu panggilan per bingkai (3 sampai 5 panggilan) yang ditampilkan pada Gerbang Konfirmasi Langkah 4 sebelum dijalankan. `--quality` mendukung `draft`, `standard`, dan `high` (default). OpenAI memetakan `draft` ke `low`, `standard` ke `medium`, dan `high` ke `high`. OpenRouter memetakan `--quality` per model melalui `quality_tiers` (memetakan `standard` ke `high` pada `black-forest-labs/flux-3-1-image` dengan catatan stderr, dan menghilangkan `quality` pada model tanpa tingkat kualitas). Gemini mengabaikan `--quality` dengan catatan stderr.
- **Pemulihan kegagalan manual.** Visualkan tidak pernah berpindah diam-diam antara Auto Mode dan API Mode atau antarpenyedia API. Jika Auto Mode mencapai batas kuota atau API mengembalikan `402` atau `429`, Visualkan menyimpan Analisis Konten Langkah 3 dan prompt Langkah 5 tetap utuh serta meminta konfirmasi peralihan rute manual sebelum mengulang Langkah 6.
- **Kebersihan prompt.** API Mode mendukung `--prompt-file -` (stdin) dan `--delete-prompt-file` agar file prompt sementara tidak tertinggal di ruang kerja Anda.
- **Rute OpenRouter.** Saat Anda memakai OpenRouter, prompt yang telah disetujui diteruskan ke penyedia model pihak ketiga sesuai slug model yang dipilih.
