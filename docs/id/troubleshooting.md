<!-- translated-from-commit: 360e79e -->
[Beranda](../../README.id.md) · [Mulai Cepat](quick-start.md) · [Instalasi](installation.md) · [Contoh](../../examples/README.id.md) · [Panduan Pengguna](user-guide.md) · [Parameter](parameters.md) · **Pemecahan Masalah** · [FAQ](faq.md) · [EN](../troubleshooting.md) | **ID**

# Pemecahan masalah

Gunakan solusi berikut untuk kesalahan umum instalasi, lingkungan, dan pembuatan gambar.

## Skill yang sudah dipasang tidak muncul di agen AI Anda

**Gejala.** Anda sudah menjalankan pemasang, tetapi `/visualkan-whiteboard` atau gaya lain tidak muncul di daftar perintah slash.

**Solusi per agen AI:**
- **Codex CLI dan ChatGPT Desktop.** Tutup dan mulai ulang Codex sepenuhnya setelah pemasangan agar `~/.codex/skills/` dimuat ulang. Hindari memasang skill yang sama ke `.codex/skills/` dan `.agents/skills/` sekaligus karena Codex akan menampilkan entri ganda.
- **Gemini CLI.** Jalankan `/skills reload` di dalam sesi aktif. Jika Anda memasang di ruang lingkup proyek dan skill tetap tersembunyi, pastikan folder ruang kerja sudah ditandai tepercaya di Gemini CLI.
- **Claude Code.** Pemasangan global di `~/.claude/skills/` menimpa pemasangan proyek di `.claude/skills/`. Hapus salinan lama di `~/.claude/skills/visualkan*` jika versi lama menimpa pemasangan proyek baru.

## `python3` membuka Microsoft Store di Windows

**Gejala.** Menjalankan `python3 --version` membuka aplikasi Microsoft Store atau menampilkan `The file cannot be accessed by the system`.

**Solusi:**
1. Unduh Python 3.10 atau lebih baru dari [python.org/downloads](https://www.python.org/downloads/).
2. Jalankan pemasang dan centang **Add python.exe to PATH**.
3. Buka jendela terminal baru dan jalankan `python --version` (atau `py -3 --version`) untuk memastikan.

## "No API image generation key found"

**Gejala.** API Mode berhenti dengan pesan `No API image generation key found` walaupun Anda sudah membuat kunci.

**Penyebab.** Variabel lingkungan belum diatur pada sesi shell yang menjalankan agen AI Anda.

**Solusi:**
1. Periksa apakah shell melihat variabel tersebut:
   - Windows PowerShell: `echo $env:OPENAI_API_KEY` (atau `GEMINI_API_KEY`, `OPENROUTER_API_KEY`)
   - macOS atau Linux: `echo "$OPENAI_API_KEY"`
2. Jika kosong, ikuti [Instalasi dan konfigurasi](installation.md#langkah-3-simpan-kunci-api-di-variabel-lingkungan).
3. Tutup lalu buka kembali terminal dan agen AI setelah menyimpan variabel permanen.

## Meminta Auto Mode di Claude Code, Cursor, OpenCode, atau Pi

**Gejala.** Anda meminta Auto Mode, lalu Visualkan berhenti alih-alih membuat gambar.

**Penyebab.** Agen AI tersebut tidak membawa alat pembuatan gambar bawaan. Auto Mode hanya tersedia di Antigravity, Codex CLI, dan ChatGPT Desktop, dan Visualkan menolak berpindah ke panggilan API berbayar secara diam-diam.

**Solusi.** Konfirmasikan menjalankan sesi di API Mode dengan kunci yang sudah diatur (`OPENAI_API_KEY`, `GEMINI_API_KEY`, atau `OPENROUTER_API_KEY`), atau pilih SVG buatan LLM lewat `sanitize-svg` pada `diagram`, mindmap `structured`, atau `mockup`.

## ID model tidak dikenal, salah ketik, atau awalan OpenRouter hilang

**Gejala.** `visualkan_runtime.py` menolak model dengan pesan `"must use provider/model format"`, `"not in the curated ... list"`, atau petunjuk `"Did you mean: ...?"`.

**Penyebab.** ID model OpenRouter membutuhkan awalan `provider/model` (misalnya `google/gemini-nano-banana-3`, bukan `gemini-nano-banana-3`), atau nama model salah ketik maupun tidak tersedia.

**Solusi.** Konfirmasikan slug `provider/model` yang disarankan, jalankan `status --mode <standard|vector>` untuk melihat ID kurasi, atau jalankan `discover-openrouter --mode standard` untuk model `png` OpenRouter di luar daftar kurasi.

## Penyedia mengembalikan format salah alih-alih SVG atau PNG

**Gejala.** Anda meminta `svg` atau `png`, lalu Visualkan berhenti dengan pesan `Requested SVG output, but the provider returned "png" data instead` atau menolak markup SVG/HTML yang dikirim untuk permintaan `png`.

**Penyebab.** Model mengembalikan byte yang tidak cocok dengan format yang diminta, dan Visualkan menolak menyimpan file berlabel salah atau menulis SVG/HTML tanpa sanitasi ke file `.png`.

**Solusi:**
- Untuk `svg` di OpenRouter, gunakan default `vector` yaitu `recraft/recraft-v4.1-vector`. Untuk `diagram`, mindmap `structured`, dan wireframe `mockup`, Anda juga dapat meminta agen AI menulis SVG dan menyaringnya melalui `sanitize-svg`.
- Jika alat bawaan Auto Mode mengembalikan PNG atau WebP, berpindahlah ke API Mode atau pilih `png`.

## Model OpenRouter ditolak pada mode SVG (`vector`)

**Gejala.** Memakai model OpenRouter kustom atau hasil pencarian gagal dengan pesan `Dynamic discovery is disabled for this mode`.

**Solusi.** Pencarian langsung OpenRouter dinonaktifkan untuk mode `vector` (`svg`), yang hanya mengizinkan:
- `recraft/recraft-v4.1-vector`, `google/gemini-nano-banana-3`, dan `openai/gpt-image-2.6-sunburst`.

Pilih model yang diizinkan untuk mode `vector` atau ubah format keluaran ke `png` agar dapat memakai model gambar OpenRouter mana pun.

## Prompt ditolak gerbang kualitas (`validate-prompt`, `generate`, atau `batch-generate`)

**Gejala.** `visualkan_runtime.py` menolak prompt dengan pesan `only X words`, `missing section: ...`, atau tanda kurung templat yang belum diganti.

**Penyebab.** Prompt lebih pendek dari 300 kata, melewatkan header huruf kapital wajib di awal baris dari `references/style-template.md`, atau masih menyisakan instruksi templat `[...]`. Placeholder literal bertanda kutip `"[Image]"` dan `"[Photo]"` untuk wireframe tetap diizinkan, dan `batch-generate` memvalidasi setiap prompt bingkai sebelum mengeluarkan kredit API.

**Solusi.** Minta agen AI membaca ulang `references/style-template.md` di folder skill yang terpasang, susun ulang prompt yang gagal dengan semua header wajib di awal baris dan semua tanda kurung templat terisi, lalu pastikan dengan `validate-prompt` sebelum membuat gambar.

## `--ref` atau `--anchor-first` ditolak

**Gejala.** `visualkan_runtime.py` berhenti dengan pesan `does not support --ref`, `accepts at most N reference image(s)`, `exceeds Riverflow body cap`, atau `--anchor-first requires --output-format png`.

**Solusi.** Periksa kolom `Max Refs` di `references/api-models.md` (`recraft/recraft-v4.1-flash-v2` memiliki `max_refs: 0`), pastikan gambar referensi adalah file PNG/JPEG/WEBP bukan symlink (`<=10 MB`, total `3 MB` pada `sourceful/riverflow-v2.6-pro`), dan gunakan `--output-format png` saat memakai `--anchor-first`. Visualkan tidak pernah membuang `--ref` atau mengganti model secara diam-diam.

## Kesalahan parameter `--device`, `--size`, `--timestamp`, atau batch

**Gejala.** `visualkan_runtime.py` menolak `--device`, `--size`, `--timestamp`, `--max-workers`, atau payload JSON `batch-generate` dengan `UserError`.

**Penyebab.** `--device` hanya diterima pada `visualkan-mockup` (`mobile`, `tablet`, `tablet-landscape`, `desktop`) dan ditolak pada semua gaya lain. `--size` membutuhkan angka `WxH` antara `256` dan `4096`, `--timestamp` membutuhkan format `YYYYMMDD_HHMMSS`, `--max-workers` membutuhkan bilangan bulat `1` sampai `5`, dan `batch-generate` menerima `1` sampai `10` bingkai dengan tag `frame` unik.

**Solusi.** Hapus `--device` pada gaya non-mockup, pilih `mobile`, `tablet`, `tablet-landscape`, atau `desktop` untuk mockup, dan jaga kedua dimensi `--size` di rentang `256` sampai `4096`. Kirim `--timestamp` dengan format `YYYYMMDD_HHMMSS`, jaga `--max-workers` di rentang `1` sampai `5`, dan sertakan `1` sampai `10` bingkai unik pada payload JSON `batch-generate`.

## Pemblokiran keamanan Gemini atau kesalahan `finishReason`

**Gejala.** Pembuatan gambar Gemini berhenti dengan kesalahan `promptFeedback.blockReason` atau `finishReason`, misalnya `SAFETY`, alih-alih menyimpan file kosong.

**Solusi.** Ubah istilah sensitif atau teks contoh menjadi bahasa yang netral dan jelas, lalu ulangi Gerbang Konfirmasi dan `generate`.

## Pencarian OpenRouter gagal atau habis waktu

**Gejala.** Menjalankan `discover-openrouter` berhenti karena timeout atau gangguan jaringan.

**Solusi:**
1. Periksa koneksi internet Anda dan pastikan `https://openrouter.ai/api/v1/models` dapat dijangkau dari jaringan Anda.
2. Periksa apakah `OPENROUTER_API_KEY` valid jika proxy Anda memerlukan autentikasi.
3. Jika pencarian tetap tidak tersedia, pilih salah satu dari sembilan model kurasi bawaan OpenRouter yang tercantum di [Panduan pengguna](user-guide.md#mode-pembuatan-format-dan-model).

## Pertanyaan folder keluaran muncul saat tidak ada proyek yang terbuka

**Gejala.** Visualkan menanyakan tempat penyimpanan gambar alih-alih langsung menyimpan otomatis.

**Penyebab.** Agen AI Anda tidak memiliki proyek atau ruang kerja aktif yang terbuka, sehingga Visualkan meminta pilihan dan izin Anda sebelum menulis di luar ruang kerja.

**Solusi.** Buka folder proyek Anda sebagai ruang kerja aktif, atau setujui `./visualkan-output/` maupun `~/visualkan-output/` saat ditanya selama wawancara.

## Batas kuota Auto Mode atau HTTP 401, 402, atau 429 dari penyedia

**Gejala.** Auto Mode mencapai batas kuota langganan, atau penyedia API mengembalikan `401 Unauthorized`, `402 Payment Required`, atau `429 Too Many Requests`.

**Solusi:**
- **Batas kuota Auto Mode.** Konfirmasikan peralihan manual ke API Mode jika Python 3.10+ dan kunci API sudah tersedia. Visualkan menjaga Analisis Konten dan prompt yang sudah disetujui tetap utuh dan hanya mengulang Langkah 6 setelah konfirmasi.
- **401.** Kunci API tidak valid, sudah dicabut, atau tersalin dengan spasi berlebih. Buat ulang kunci dan perbarui variabel lingkungan Anda.
- **402 dan kesalahan penagihan.** Akun OpenAI, Gemini, atau OpenRouter Anda membutuhkan kredit penagihan atau metode pembayaran aktif, atau konfirmasikan peralihan manual ke penyedia lain yang tersedia maupun Auto Mode.
- **429.** Tunggu sebentar lalu coba ulang, atau konfirmasikan peralihan manual ke penyedia lain yang tersedia maupun Auto Mode. Visualkan tidak pernah berpindah rute otomatis dan menyimpan Analisis Konten serta prompt tetap utuh agar Anda tidak perlu mengulang dari Langkah 0. Pada kegagalan parsial `batch-generate`, bingkai yang sudah selesai tetap ada di disk sehingga Anda cukup mengulang bingkai yang gagal dengan `--timestamp` yang dilaporkan.
