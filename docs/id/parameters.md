<!-- translated-from-commit: 360e79e -->
[Beranda](../../README.id.md) · [Mulai Cepat](quick-start.md) · [Instalasi](installation.md) · [Contoh](../../examples/README.id.md) · [Panduan Pengguna](user-guide.md) · **Parameter** · [Pemecahan Masalah](troubleshooting.md) · [FAQ](faq.md) · [EN](../parameters.md) | **ID**

# Referensi parameter

Setiap skill Visualkan berbagi sekumpulan parameter inti dan menambahkan opsi khusus gaya sesuai kebutuhan tata letaknya.

## Cara mengatur parameter

Anda tidak perlu menghafal flag perintah. Mulai dari topik singkat, lalu skill memandu setiap opsi yang belum terisi di Bagian 1 wawancara. Untuk melewati pertanyaan, sertakan pilihan dalam bahasa alami atau sintaks singkat `option=value` langsung di prompt awal Anda. Flag CLI lama (`--style`, `--draw-level`, `--complexity`) telah dipensiunkan sejak `v0.1.0`.

Bahasa alami:

```text
/visualkan-mockup Hi-fi dark desktop admin dashboard in 3 frames
```

Sintaks singkat:

```text
/visualkan-mockup device=desktop, fidelity=hi-fi, theme=dark, frames=3 Admin dashboard
```

## Parameter bersama (keenam skill)

| Parameter | Nilai dan default | Fungsi | Contoh prompt |
|---|---|---|---|
| Format keluaran | `png` (default), `svg` | Jenis file keluaran dan mode pembuatan (`standard` atau `vector`). SVG yang sudah ada dapat diganti temanya secara lokal dengan `retheme-svg` memakai `editorial-slate`, `warm-studio`, `nordic-blueprint`, `high-contrast-mono`, atau `--primary-color #HEX` | `as svg` atau `format=svg` |
| Ukuran dan orientasi | Default gaya atau perangkat, `landscape` (`1536x1024`), `portrait` (`1024x1536`), `square` (`1024x1024`), atau `WxH` kustom (`256` sampai `4096`) | Rasio aspek dan dimensi piksel gambar | `portrait` atau `size=1024x1536` |
| Karakter gambar (`draw_feel`) | `sketch`, `normal` (default), `polished` | Karakter garis, tingkat kerapian, dan tekstur | `rough sketch` atau `draw_feel=polished` |
| Kepadatan informasi | `simple` (3 sampai 4 bagian), `moderate` (5 sampai 7 bagian; default kecuali presentasi), `detailed` (8 sampai 12 bagian) | Jumlah bagian konten dan kedalaman rincian | `detailed` atau `density=simple` |
| Mode bingkai | `single` (default), `multi-frame` (3 sampai 5 bingkai; mode mengikuti gaya) | Satu gambar atau seri 3 sampai 5 bingkai yang dibuat serentak di bawah satu timestamp (`batch-generate` pada API Mode, atau panggilan paralel bawaan pada Auto Mode bila didukung) | `in 4 frames` atau `frames=multi-frame` |
| Bahasa keluaran | Bahasa apa pun (default mengikuti bahasa input Anda) | Bahasa teks untuk label di dalam gambar, diatur saat wawancara dan bukan lewat flag CLI | `with English labels` atau `language=Japanese` |
| Keluaran (`output`) | `image only` (default), `image + markdown brief` | Menyimpan file brief `<prefix>_<timestamp>.md` berdampingan dengan YAML frontmatter metadata (tanggal buat, gaya, agen AI, rute, model) serta daftar keluaran, prompt, nama file referensi saja, tabel parameter, spesifikasi visual, dan prompt akhir | `save markdown brief` atau `output=image+brief` |
| Rute pembuatan dan kualitas | Auto Mode (default pada agen AI yang didukung; dapat diubah per sesi) atau API Mode (`openai`, `gemini`, atau `openrouter` beserta ID model); kualitas `draft`, `standard`, atau `high` (default) | Backend gambar yang dipakai dan kualitas pembuatan (OpenAI `draft`=`low`, `standard`=`medium`, `high`=`high`; dipetakan pada model OpenRouter yang mendukung dengan `standard` dipetakan ke `high` pada `flux-3-1-image`; diabaikan dengan catatan pada model tanpa tingkat kualitas) | `use API Mode with OpenAI gpt-image-2.6-sunburst` atau `provider=openai, quality=draft` |
| Gambar referensi (`--ref`, `--anchor-first`) | `--ref <path>` opsional yang dapat diulang (PNG/JPEG/WEBP, `<=10 MB`, batas total `3 MB` pada `riverflow-v2.6-pro`), serta `--anchor-first` pada `batch-generate` format `png` | Menjaga konsistensi visual antarbingkai lewat multipart OpenAI `POST /v1/images/edits`, Gemini `inlineData`, atau OpenRouter `input_references`. Langsung berhenti pada model dengan `supports_ref: false` atau melebihi `max_refs` | `match brand-ref.png` atau `anchor-first 3-slide deck` |

## Parameter khusus gaya dan contoh

### `visualkan-whiteboard`

- **Default.** `1536x1024` (lanskap), kepadatan `moderate`, mode multi-frame `progressive-build`.

| Parameter | Nilai | Default | Fungsi |
|---|---|---|---|
| `theme` | `light`, `dark` | `light` | Papan tulis putih (`light`) atau papan tulis batu gelap (`dark`) |

Bahasa alami:

```text
/visualkan-whiteboard Explain how DNS works as a sketch portrait whiteboard in 3 frames
```

Sintaks singkat:

```text
/visualkan-whiteboard orientation=portrait, draw_feel=sketch, frames=3 Explain how DNS works
```

### `visualkan-infographic`

- **Default.** `1024x1536` (potret), kepadatan `moderate`, mode multi-frame `progressive-build`.

| Parameter | Nilai | Default | Fungsi |
|---|---|---|---|
| `layout` | `numbered-steps`, `comparison`, `timeline`, `summary-cards`, `bento-grid`, `comparison-matrix`, `hierarchical-layers`, `funnel`, `circular-flow`, `dense-modules` | `numbered-steps` | Pola tata letak spasial yang dimuat saat dibutuhkan dari `references/layouts/<layout>.md` (`1536x1024` disarankan untuk `timeline`, `comparison`, `comparison-matrix`) |
| `visual_style` | `editorial-clean`, `craft-handmade`, `morandi-journal`, `blueprint-tech`, `bold-graphic`, `aged-academia`, `ikea-manual`, `retro-grid`, `custom` | `editorial-clean` | Gaya visual dan palet yang dimuat saat dibutuhkan dari `references/styles/<visual_style>.md` (dilewati saat `custom`) |
| `theme` | `light`, `dark` | `light` | Kontras permukaan terang atau gelap yang selaras dengan `visual_style` pilihan |

Bahasa alami:

```text
/visualkan-infographic Compare SQL and NoSQL side by side in polished detail
```

Sintaks singkat:

```text
/visualkan-infographic layout=comparison, draw_feel=polished, density=moderate Compare SQL and NoSQL
```

### `visualkan-presentation`

- **Default.** `1536x1024` (lanskap), kepadatan `simple` (3 sampai 4 poin utama), mode multi-frame `slide-deck`.

| Parameter | Nilai | Default | Fungsi |
|---|---|---|---|
| `theme` | `auto`, `dark`, `light` | `auto` | Nada latar belakang slide dan kontras teks |

Bahasa alami:

```text
/visualkan-presentation Summarize our Q3 launch on a dark keynote slide with 3 takeaways
```

Sintaks singkat:

```text
/visualkan-presentation theme=dark, density=simple, frames=slide-deck Q3 launch summary
```

### `visualkan-diagram`

- **Default.** `1024x1024` persegi, kepadatan `moderate`, mode multi-frame `progressive-build`. Diagram Mermaid `LR`, `RL`, atau 4+ aktor sekuens memilih `1536x1024` otomatis, sedangkan alur `TD` atau `TB` tinggi memilih `1024x1536`.

| Parameter | Nilai | Default | Fungsi |
|---|---|---|---|
| `theme` | `light`, `dark` | `light` | Latar belakang diagram dan palet kontras |

Bahasa alami:

```text
/visualkan-diagram Draw a dark-mode polished OAuth2 login flow as an SVG
```

Sintaks singkat:

```text
/visualkan-diagram theme=dark, draw_feel=polished, format=svg OAuth2 login flow
```

### `visualkan-mindmap`

- **Default.** `1536x1024` (lanskap), kepadatan `moderate`, mode multi-frame `progressive-build`.

| Parameter | Nilai | Default | Fungsi |
|---|---|---|---|
| `variant` | `colorful`, `structured` | `colorful` | Cabang radial organik (`colorful`) atau tata letak ortogonal bergaya XMind (`structured`) |
| `theme` | `light`, `dark` | `light` | Kontras latar belakang terang atau gelap untuk simpul cabang |

Bahasa alami:

```text
/visualkan-mindmap Create a structured XMind-style map of Python testing tools with detailed density
```

Sintaks singkat:

```text
/visualkan-mindmap variant=structured, density=detailed Python testing tools
```

### `visualkan-mockup`

- **Default.** Kepadatan `moderate`, mode multi-frame `user-flow`. Ukuran mengikuti `device`. `mobile` (`1024x1536`), `tablet` (`1024x1536`), `tablet-landscape` (`1536x1024`), `desktop` (`1536x1024`).

| Parameter | Nilai | Default | Fungsi |
|---|---|---|---|
| `device` | `mobile`, `tablet`, `tablet-landscape`, `desktop` | `mobile` | Bingkai perangkat dan ukuran kanvas default |
| `platform` | `auto`, `ios`, `android`, `web`, `desktop` | `auto` | Elemen antarmuka OS/browser di dalam bingkai perangkat terpilih |
| `fidelity` | `wireframe`, `hi-fi` | `wireframe` | Wireframe abu-abu tingkat rendah atau UI berwarna detail tinggi |
| `theme` | `light`, `dark` | `light` | Latar belakang antarmuka dan palet warna di dalam bingkai perangkat |

Bahasa alami:

```text
/visualkan-mockup Hi-fi dark-mode desktop admin dashboard with 4 metric cards and an orders table
```

Sintaks singkat:

```text
/visualkan-mockup device=desktop, fidelity=hi-fi, theme=dark Admin dashboard with 4 metric cards and orders table
```
