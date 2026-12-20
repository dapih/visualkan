<!-- translated-from-commit: 360e79e -->
[Beranda](../../README.id.md) · [Mulai Cepat](quick-start.md) · [Instalasi](installation.md) · [Contoh](../../examples/README.id.md) · [Panduan Pengguna](user-guide.md) · [Parameter](parameters.md) · [Pemecahan Masalah](troubleshooting.md) · **FAQ** · [EN](../faq.md) | **ID**

# Pertanyaan yang sering diajukan

Temukan jawaban atas pertanyaan umum mengenai pemasangan, konfigurasi, dan penggunaan Visualkan.

## Apakah saya perlu memasang Python?

Hanya jika Anda memakai API Mode, atau menjalankan `sanitize-svg` untuk keluaran SVG buatan LLM. Anda tidak perlu Python untuk memasang skill Visualkan, dan tidak perlu Python pada Auto Mode di Antigravity, Codex CLI, ChatGPT Desktop, atau Gemini CLI enterprise/API key. Brief Markdown pendamping memakai `visualkan_runtime.py write-brief` bila Python terpasang dan beralih ke `Write` bawaan pada Auto Mode bila Python tidak tersedia.

Agen AI tidak memasang Python secara otomatis. Sebagian besar sistem macOS dan Linux sudah memiliki Python 3, sementara pengguna Windows yang menjalankan API Mode dapat memasang Python 3.10 atau lebih baru dari [python.org/downloads](https://www.python.org/downloads/). Skrip Visualkan hanya memakai pustaka standar Python, sehingga tidak memerlukan `pip install`.

## Apakah saya perlu kunci API untuk menggunakan Visualkan?

Tidak, jika Anda memakai Antigravity, Codex CLI, ChatGPT Desktop, atau Gemini CLI enterprise/API key. Agen AI tersebut memakai Auto Mode yang memanggil alat gambar bawaan tanpa biaya API tambahan. Anda hanya perlu kunci API (`OPENAI_API_KEY`, `GEMINI_API_KEY`, atau `OPENROUTER_API_KEY`) pada agen AI tanpa alat gambar bawaan seperti Claude Code, OpenCode, Cursor, atau Pi, atau saat Anda ingin memilih model API tertentu.

## Bisakah saya memasang satu gaya saja tanpa keenamnya?

Bisa. Setiap skill di `skills/` berdiri sendiri tanpa ketergantungan lintas skill. Jalankan `npx skills add dapih/visualkan -s visualkan-whiteboard`, atau ganti `visualkan-whiteboard` dengan nama skill lain dari keenam pilihan yang ada.

## Apa yang terjadi pada `visualkan-wizard` dan flag CLI `--style`?

Keduanya dipensiunkan sejak `v0.1.0`. Mengetik flag perintah di dalam chat terasa canggung bagi pengguna nonteknis, dan merawat skill wizard terpisah menggandakan langkah pemasangan. Setiap skill mandiri kini sudah memiliki wawancara interaktif dua bagian di dalam alurnya, sambil tetap mendukung pengisian awal dengan bahasa alami.

## Mengapa Visualkan mengajukan pertanyaan sebelum membuat gambar?

Model gambar menggambar apa yang Anda sebutkan dan menebak semua yang dibiarkan samar. Menanyakan opsi pasti beserta 1 sampai 3 pertanyaan klarifikasi mencegah pemborosan panggilan gambar dan mengenali topik padat yang lebih cocok menjadi seri `progressive-build`, `slide-deck`, atau `user-flow` 3 sampai 5 bingkai. Anda juga dapat memeriksa rencana konfirmasi sebelum prompt ditulis atau kredit API terpakai. Jika input Anda sudah siap dan nilai default cocok, balas `"use defaults"` di Bagian 1 untuk langsung ke Analisis Konten dan Konfirmasi.

## Bisakah Visualkan membaca file proyek, basis kode, atau URL saya?

- **File dan basis kode.** Bisa, setelah isinya berada di chat. Minta agen AI membaca atau merangkumnya pada giliran yang sama, misalnya `Read docs/api-spec.md, then /visualkan-diagram the auth flow`, atau lampirkan file lewat fitur sebutan file agen AI Anda.
- **Alasan harus dibagikan lebih dulu.** Ini adalah batas keamanan yang disengaja. Visualkan membatasi akses `Read` miliknya ke file templat internal agar skill tidak dapat memindai ruang kerja atau menyalin rahasia `.env` ke prompt gambar eksternal.
- **Yang terjadi jika Anda lupa.** Tidak ada yang rusak. Jika Anda hanya menulis path file atau nama folder, skill berhenti sejenak di Langkah 0 dan meminta Anda membiarkan agen AI membaca atau menempelkan isinya ke chat terlebih dahulu.
- **URL.** Skill Visualkan tidak dapat mengambil halaman web karena `visualkan_runtime.py` hanya menghubungi ketiga endpoint API gambar. Jika agen AI Anda memiliki alat pencarian atau pengambilan web, minta ia mengambil dan merangkum URL ke chat lebih dulu, lalu jalankan skill Visualkan dari ringkasan tersebut.

## Bisakah saya menulis prompt dalam satu bahasa dan membuat label dalam bahasa lain?

Bisa. Keenam skill menyediakan langkah bahasa keluaran saat wawancara, bukan flag CLI atau kunci file konfigurasi terpisah. Secara default, label gambar mengikuti bahasa input Anda. Sebutkan bahasa lain secara biasa di dalam prompt atau balasan wawancara, misalnya meminta label bahasa Inggris dari catatan bahasa Indonesia, untuk menggantinya.

## Penyedia dan model API mana yang sebaiknya saya pilih pertama kali?

- **OpenAI.** Mulai dari default `gpt-image-2.6-sunburst`.
- **Gemini.** Mulai dari default `gemini-nano-banana-3`. Google AI Studio sering menyediakan paket gratis untuk mencoba.
- **OpenRouter.** Mulai dari `bytedance-seed/seedream-5-5` untuk `png` (mode `standard`) atau `recraft/recraft-v4.1-vector` untuk `svg` (mode `vector`). Gunakan pencarian langsung OpenRouter saat wawancara untuk `png` jika ingin membandingkan harga dan model lebih baru.

## Berapa biaya pembuatan satu gambar?

- **Auto Mode.** Sudah termasuk dalam paket langganan Antigravity, ChatGPT, Codex, atau Gemini enterprise Anda.
- **API Mode.** OpenAI, Google, dan OpenRouter menagih per gambar atau token sesuai tarif API yang berlaku (terpisah dari langganan chat konsumen). Mode `multi-frame` memvalidasi setiap prompt sebelum memakai kredit dan menjalankan 3 sampai 5 panggilan serentak (`batch-generate` pada API Mode, atau panggilan paralel bawaan pada Auto Mode bila didukung). Gerbang Konfirmasi selalu menampilkan jumlah panggilan sebelum prompt dibangun. `--quality` mendukung `draft`, `standard`, dan `high` (default). OpenAI memetakan `draft` ke `low`, `standard` ke `medium`, dan `high` ke `high`. OpenRouter memetakan `--quality` per model melalui `quality_tiers` (memetakan `standard` ke `high` pada `black-forest-labs/flux-3-1-image` dengan catatan stderr, dan menghilangkan `quality` pada model tanpa tingkat kualitas). Gemini mengabaikan `--quality` dengan catatan stderr. Pencarian langsung OpenRouter menampilkan harga per model sebelum Anda memilih.

## Data apa yang dikirim keluar dari mesin saya saat memakai API Mode?

Visualkan hanya mengirim prompt visual yang telah disusun (dan gambar referensi `--ref` yang Anda berikan secara eksplisit) ke endpoint HTTPS penyedia pilihan (`api.openai.com/v1/images/generations` atau `/v1/images/edits` saat memakai `--ref`, `generativelanguage.googleapis.com`, atau `openrouter.ai`). Skill hanya memakai konten yang dibagikan dalam percakapan, melewati rahasia serta nilai `.env`, dan meminta persetujuan Anda atas endpoint, model, dan jumlah panggilan di Gerbang Konfirmasi sebelum membangun atau mengirim prompt. Saat Anda memilih OpenRouter, prompt diteruskan ke penyedia pihak ketiga yang menjalankan model tersebut.

## Bisakah Visualkan membuat file vektor SVG atau animated GIF?

Visualkan hanya mendukung `png` dan `svg`. Keluaran animated GIF dan static GIF telah dihapus sejak `v0.1.7`.

- **`svg` (mode `vector`).** Mengarahkan OpenRouter ke `recraft/recraft-v4.1-vector` secara default dan menyaring XML/CSS/URI tidak aman melalui pemeriksaan allowlist ketat pada `sanitize_svg`. Untuk `diagram`, mindmap `structured`, dan wireframe `mockup`, agen AI Anda juga dapat menulis SVG deterministik lalu menyimpannya lewat `visualkan_runtime.py sanitize-svg` tanpa biaya API.
- **Catatan Auto Mode.** Alat gambar bawaan agen AI biasanya menghasilkan gambar raster PNG atau WebP. Jika Anda memilih `svg` di Auto Mode, Visualkan memberi peringatan lalu menawarkan berpindah ke API Mode, SVG buatan LLM, atau `png`.

## Bisakah saya berpindah antara Auto Mode dan API Mode?

- **Auto Mode ke API Mode (Antigravity, Codex CLI, ChatGPT Desktop).** Bisa. Pastikan Python 3.10+ dan kunci API penyedia tujuan (`OPENAI_API_KEY`, `GEMINI_API_KEY`, atau `OPENROUTER_API_KEY`) sudah diatur di lingkungan Anda, lalu minta API Mode, penyedia, atau model tertentu (misalnya `Use Nano Banana 2.1`). Jika kunci belum diatur, Visualkan berhenti dengan panduan pengaturan dan menanyakan apakah Anda ingin mengatur kunci atau tetap di Auto Mode tanpa berpindah diam-diam.
- **Agen khusus API ke Auto Mode (Claude Code, OpenCode, Cursor, Pi).** Agen tersebut tidak menyertakan alat gambar bawaan. Jika Anda meminta Auto Mode di sana, Visualkan menyampaikannya secara transparan tanpa menagih kunci API diam-diam, lalu menawarkan API Mode atau SVG buatan LLM tanpa biaya bila didukung.

## Apa yang terjadi jika kuota langganan atau kredit API habis di tengah proses?

Visualkan tidak pernah berpindah penyedia atau akun penagihan secara diam-diam karena itu akan melewati persetujuan biaya dan transfer data pada Langkah 4. Visualkan mencetak pesan kesalahan apa adanya dan menjaga Analisis Konten serta prompt tetap utuh. Visualkan memeriksa alternatif yang tersedia (`visualkan_runtime.py status` atau Auto Mode) lalu meminta Anda menyetujui peralihan manual sebelum mengulang hanya langkah pembuatan yang gagal. Pada kegagalan parsial `batch-generate`, bingkai yang selesai tetap tersimpan di disk sehingga Anda cukup mengulang bingkai yang gagal dengan `--timestamp` yang sama.

## Di mana gambar hasil dan preferensi model disimpan?

- **Gambar.** Disimpan di `<workspace>/visualkan-output/` saat ruang kerja terbuka, atau di folder yang Anda setujui saat konfirmasi bila tidak ada ruang kerja. Nama file mengikuti `<prefix>_<yyyymmdd>_<hhmmss>.<ext>`, atau `<prefix>_<yyyymmdd>_<hhmmss>_fXofY.<ext>` untuk seri `--frame` dan percobaan ulang bingkai tunggal.
- **Brief Markdown pendamping.** Bila Anda memilih `image + markdown brief`, Visualkan menulis satu file `<prefix>_<yyyymmdd>_<hhmmss>.md` per sesi di folder yang sama yang mencantumkan setiap nama file bingkai pada sesi multi-frame. Metadata sesi (`created_at`, `style`, `agent_harness`, `llm_model`, `route`, `provider`, `image_model`) disimpan sebagai YAML frontmatter bertanda kutip ganda, sementara daftar keluaran, prompt, nama file referensi saja, tabel parameter, spesifikasi visual, dan prompt akhir disimpan di isi Markdown.
- **Preferensi model default.** Diatur lewat empat variabel lingkungan baca-saja opsional (`VISUALKAN_STANDARD_PROVIDER`, `VISUALKAN_STANDARD_MODEL`, `VISUALKAN_VECTOR_PROVIDER`, dan `VISUALKAN_VECTOR_MODEL`) yang Anda kelola di luar Visualkan. Variabel lama `VISUALKAN_VECTOR_GIF_*` telah dihapus pada `v0.1.8`.
- **Tema kurasi dan penggantian tema SVG tanpa API.** Keenam skill menyertakan 4 preset tema WCAG (`editorial-slate`, `warm-studio`, `nordic-blueprint`, `high-contrast-mono`) di `references/themes/`. Ganti palet SVG tanpa panggilan API memakai `visualkan_runtime.py retheme-svg`.

## Bagaimana cara memperbarui atau mencopot Visualkan?

- **Perbarui dengan `npx skills`.** Jalankan `npx skills update`.
- **Perbarui sebagai plugin Claude Code.** Jalankan `/plugin update visualkan@visualkan`.
- **Copot pemasangan.** Hapus folder `visualkan-*` dari direktori skill agen AI Anda, seperti `.claude/skills/visualkan-whiteboard/` atau `~/.agents/skills/visualkan-whiteboard/`.
