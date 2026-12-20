# Kila Auto Studio — 4-Agent Automated T-Shirt Studio (100% Cloud 24/7 • Rp0)

Sistem otomatis 4 agent yang berjalan **setiap hari jam 07:00 WIB di Cloud (tanpa menyalakan laptop)** untuk **Kila Lifewear** (atau brand kaos apapun), lengkap dengan dashboard review yang di-deploy ke **Cloudflare Pages**.

## 4 Peran Agent Otomatis
1. **Agent Desainer (`agents/trend_scout.py` + `agents/designer.py`)**
   - Setiap pagi memanen tren live dari **Google Trends (ID/US/JP)** + **Google News (Konser Musik, Anime/Gaming/Pokémon, Streetwear & Olahraga)**.
   - **Gemini Flash (Free Tier)** menyaring 3 tren paling layak jadi kaos (Slot 1 Pop Culture/Gaming/Anime, Slot 2 Musik/Konser/Band, Slot 3 Streetwear/Lifestyle/Olahraga).
   - Generate **3 desain kaos DTF-friendly** (gaya *Vintage Bootleg / Fan-Art Tribute* + label risiko HAKI `🟢 AMAN` / `🟡 HATI-HATI IP` / `🔴 RISIKO TINGGI`) via **Cloudflare Workers AI (FLUX Free Tier)** dengan *auto-fallback* ke **Pollinations.ai**.
2. **Agent Copywriter (`agents/copywriter.py`)**
   - Menulis **Judul SEO Utama** & **Judul SEO Aman HAKI** (Shopee/TikTok Shop), Deskripsi Produk (Combed 24s/30s + DTF), 3 Caption Sosmed (IG, TikTok, Threads), Hashtags, **Script Video 15 Detik**, dan **Prompt Veo/Grok siap paste** (untuk dipakai gratis dengan langganan Gemini Pro Web kamu).
3. **Agent Photo Editor (`agents/photo_editor.py`)**
   - Menghapus background secara presisi lalu menghasilkan **4 foto HD per desain**:
     1. `01_artwork_dtf.png` (artwork transparan siap DTF)
     2. `02_tee_front_studio.png` (mockup kaos studio hitam/putih — mendukung template foto kaos asli di `assets/mockups/`)
     3. `03_catalog_hero.png` (foto cover marketplace 1080×1080 dengan badge spesifikasi)
     4. `04_detail_closeup.png` (zoom detail sablon + tekstur kain untuk slide carousel)
4. **Agent Video Editor (`agents/video_editor.py`)**
   - **FFmpeg** di GitHub Actions otomatis merakit 4 scene vertikal **1080×1920 (9:16, 15 detik, MP4)** dengan efek *Ken Burns* zoom/pan, transisi *fade/slide*, teks *hook* & CTA, serta beat audio lo-fi bebas hak cipta.

---

## Panduan Setup 5 Menit (100% Rp0)

### Langkah 1 — Siapkan Google Sheets & GAS Backend (`gas/Code.gs`)
1. Buat Google Sheet baru di Google Drive (misal nama: `[DB] Kila Auto Studio`).
2. Klik menu **Extensions → Apps Script**.
3. Hapus kode lama, copy-paste seluruh isi file `gas/Code.gs`, lalu klik **Save**.
4. Klik ikon **Project Settings (⚙️)** di kiri → scroll ke **Script Properties** → klik **Add script property**:
   - Property: `STUDIO_SECRET`
   - Value: buat kata sandi acak buatanmu sendiri (misal `kila-studio-2026-aman`).
5. Kembali ke Editor, pilih fungsi `setupStudioSheet` di dropdown atas, lalu klik **Run** (beri izin akses Google Drive, Sheets, dan Gmail saat diminta).
6. Klik **Deploy → New deployment → Web app**:
   - *Execute as:* **Me**
   - *Who has access:* **Anyone**
   - Klik **Deploy** dan salin **Web App URL (`https://script.google.com/macros/s/.../exec`)**.

### Langkah 2 — Deploy Dashboard ke Cloudflare Pages (`dashboard/`)
1. Push folder proyek `kila-auto-studio` ini ke repository GitHub baru (boleh **Private**).
2. Buka **Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git**.
3. Pilih repo `kila-auto-studio` kamu, isi pengaturan build:
   - **Framework preset:** `None`
   - **Build command:** *(kosongkan)*
   - **Build output directory:** `dashboard`
4. Klik **Save and Deploy** → kamu akan dapat URL live (misal `https://kila-auto-studio.pages.dev`).
5. Buka URL tersebut → klik **⚙ Koneksi GAS** → masukkan **GAS Web App URL** dan **STUDIO_SECRET** kamu → klik **Simpan & Sync Live**.
6. *(Opsional)* Salin URL Cloudflare Pages kamu ke sheet tab `Settings` kolom `DASHBOARD_URL` supaya tombol di email harian otomatis mengarah ke dashboard-mu!

### Langkah 3 — Isi GitHub Secrets (Supaya Jalan Tiap 07:00 WIB Walau Laptop Mati)
Di repo GitHub kamu, buka **Settings → Secrets and variables → Actions → New repository secret**, lalu tambahkan:

| Secret Name | Wajib? | Cara Dapat Gratis (Rp0) |
| :--- | :--- | :--- |
| `GAS_WEBAPP_URL` | **Wajib** | URL Web App `/exec` dari Langkah 1 |
| `STUDIO_SECRET` | **Wajib** | Sama persis dengan `STUDIO_SECRET` di GAS Script Properties |
| `CF_ACCOUNT_ID` & `CF_API_TOKEN` | **Sangat disarankan** | 1 token Cloudflare Workers AI langsung menggerakkan **Desainer (FLUX)** + **LLM Teks (Llama 3.3 70B)** gratis harian! |
| `GROQ_API_KEY` | **Sangat disarankan** | Gratis tanpa kartu kredit di [console.groq.com](https://console.groq.com/keys) — jauh lebih stabil & anti-429 dibanding Gemini Free Tier |
| *(GitHub Models)* | **Otomatis aktif!** | Tidak perlu isi secret apa-apa — otomatis memakai `GITHUB_TOKEN` bawaan GitHub Actions (`gpt-4o-mini` / Llama 3.3) sebagai cadangan gratis! |
| `OPENROUTER_API_KEY` | Opsional | Cadangan teks gratis tambahan di [openrouter.ai](https://openrouter.ai/keys) |
| `GEMINI_API_KEY` | Opsional | Cadangan terakhir dari Google AI Studio (bisa tidak dipakai sama sekali) |
| `RECIPIENT_EMAIL` | Opsional | Default: `oktavianusreynaldo@gmail.com` (bisa diisi beberapa email dipisah koma) |
| `DASHBOARD_URL` | Opsional | URL Cloudflare Pages kamu dari Langkah 2 |

### Langkah 4 — Uji Coba Pertama (1 Klik di GitHub!)
1. Buka tab **Actions** di repo GitHub kamu.
2. Pilih workflow **Daily 4-Agent T-Shirt Studio (07:00 WIB)**.
3. Klik **Run workflow** → biarkan `dry_run: false` → klik tombol hijau **Run workflow**.
4. Tunggu ~2–3 menit:
   - Cek kotak masuk `oktavianusreynaldo@gmail.com` — **email 3 desain tren hari ini sudah mendarat!**
   - Cek Google Drive folder `Kila_Auto_Studio/YYYY-MM-DD/` — semua PNG & video MP4 9:16 sudah tersimpan!
   - Buka Dashboard Cloudflare Pages kamu — klik **↻ Sync** untuk melihat, approve, & copy semua paket launching!

Setelah itu kamu tidak perlu melakukan apa-apa lagi — **setiap hari jam 06:45 WIB (email masuk ~07:00 WIB)** keempat agent akan bekerja otomatis di cloud meskipun laptopmu mati.
