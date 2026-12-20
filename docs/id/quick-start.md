<!-- translated-from-commit: 403bbee -->
[Beranda](../../README.id.md) · **Mulai Cepat** · [Instalasi](installation.md) · [Contoh](../../examples/README.md) · [Panduan Pengguna (EN)](../user-guide.md) · [Parameter (EN)](../parameters.md) · [Pemecahan Masalah (EN)](../troubleshooting.md) · [FAQ (EN)](../faq.md) · [EN](../quick-start.md) | **ID**

# Mulai cepat

Pasang satu skill dan simpan penjelasan visual pertama Anda dalam sekitar lima menit.

## Apa yang akan Anda buat

Anda akan memasang `visualkan-whiteboard`, melewati wawancara singkat tentang cara kerja resolusi DNS, menyetujui rencana visual sebelum prompt dibangun, lalu memeriksa hasil gambar di `visualkan-output/`.

## 1. Pasang satu skill

Buka terminal di folder proyek Anda lalu jalankan:

```bash
npx skills add dapih/visualkan -s visualkan-whiteboard
```

Jika `npx` belum tersedia, pasang [Node.js](https://nodejs.org/en/download) terlebih dahulu. Lihat [Instalasi dan konfigurasi](installation.md) untuk metode pemasangan lain.

## 2. Periksa mode pembuatan gambar

- Pengguna Antigravity, Codex CLI, ChatGPT Desktop, atau Gemini CLI enterprise/API key dapat langsung memakai Auto Mode tanpa kunci API. Layanan konsumen/individu Gemini CLI berakhir pada 18 Juni 2026 dan beralih ke Antigravity CLI (`agy`).
- Pengguna Claude Code, OpenCode, Cursor, Pi, atau agen tanpa alat gambar bawaan perlu menyiapkan satu kunci API (`OPENAI_API_KEY`, `GEMINI_API_KEY`, atau `OPENROUTER_API_KEY`). Lihat [Instalasi dan konfigurasi](installation.md#pengaturan-pembuatan-gambar).

## 3. Jalankan skill di chat

```text
/visualkan-whiteboard Jelaskan cara kerja DNS resolution
```

## 4. Selesaikan wizard wawancara 1 sampai 3 giliran

Skill menjalankan wizard singkat yang menanyakan hanya opsi yang belum terjawab, dengan pilihan default di urutan pertama.

### Bagian 1: Pengaturan wizard (1 sampai 2 giliran singkat)

Contoh giliran 1 (Kanvas dan Format):

```text
1. Output format: png (Recommended), svg
2. Size and orientation: Landscape 1536x1024 (Recommended), Portrait 1024x1536, Square 1024x1024
```

Contoh giliran 2 (Gaya gambar, Kepadatan, dan Output):

```text
1. Draw feel: normal (Recommended), sketch, polished
2. Information density: moderate (5 to 7, Recommended), simple (3 to 4), detailed (8 to 12)
3. Frame mode: single (Recommended), multi-frame (3 to 5 progressive frames)
```

Balas `Use defaults` atau `yes` kapan saja untuk langsung menuju Analisis Konten bila input Anda sudah mencukupi.

### Bagian 2: Curah gagasan adaptif (opsional)

Jika topik masih perlu difokuskan, agen mengajukan 1 sampai 3 pertanyaan terarah dengan opsi rekomendasi:

```text
1. Siapa pembaca utamanya?
   Recommended: Pengembang yang mempelajari dasar jaringan web.
2. Apakah kita telusuri satu pencarian DNS dalam 6 langkah berurutan?
   Recommended: Ya, 6 langkah berurutan.
```

Balas `Accept recommendations` atau sesuaikan ruang lingkupnya dalam bahasa biasa.

## 5. Tinjau dan setujui rencana konfirmasi (Langkah 4)

Agen membaca `references/style-template.md`, menulis Analisis Konten 7 bidang, lalu menampilkan ringkasan konfirmasi sebelum membangun prompt 300+ kata atau memanggil API:

```text
Style: visualkan-whiteboard     Options: theme=light
Format: png                     Language: Indonesian   Quality: high
Size: 1536x1024                 Draw feel: normal
Density: moderate               Frames: 1
Output: image only
API calls: 0 (Auto Mode)        Output dir: visualkan-output/
Route: Auto Mode (generate_image)
Core concept: Cara browser menerjemahkan nama domain menjadi alamat IP melalui empat server DNS.
Sections: 1. Browser & OS Cache, 2. Recursive Resolver, 3. Root Nameserver, 4. TLD Nameserver, 5. Authoritative Nameserver, 6. IP Returned
```

Balas `Confirm`, atau minta perubahan judul bagian/model terlebih dahulu.

## 6. Periksa gambar dan hasil tinjauan visual

Setelah disetujui, gambar disimpan ke folder proyek Anda:

```text
visualkan-output/whiteboard_20261212_011530.png
```

Agen menampilkan ringkasan hasil dan (jika mendukung visi) memeriksa keakuratan label agar Anda dapat memperbaiki satu bagian tanpa mengulang dari awal.

## Langkah berikutnya

- Visualisasikan dokumen Markdown atau arsitektur kode dengan meminta agen membaca file ke chat terlebih dahulu, lalu jalankan `/visualkan-diagram` atau `/visualkan-infographic`.
- Pelajari opsi lengkap di [Panduan pengguna (EN)](../user-guide.md) dan [Referensi parameter (EN)](../parameters.md).
