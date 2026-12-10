> Ini adalah terjemahan berbantuan mesin. Versi bahasa Inggris adalah yang berlaku.

# Kunci API

Hampir semua sumber di Fontes berfungsi tanpa kunci. Empat sumber memerlukan kunci gratis:

| Kunci | Membuka | Tanpa kunci |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | Prancis: Judilibre (putusan pengadilan) dan Légifrance (peraturan perundang-undangan) | Prancis nonaktif. `list_jurisdictions` menampilkannya sebagai tidak aktif. |
| `WLM_US_GOVINFO_KEY` | Amerika Serikat: pencarian govinfo (pendapat pengadilan federal, Statutes at Large, public laws) | Fontes menggunakan `DEMO_KEY` bersama: sekitar 10 pencarian per hari per alamat IP. Membuka putusan yang sudah diketahui dan US Code tidak memerlukan kunci. |
| `WLM_US_COURTLISTENER_KEY` | Pengadilan negara bagian AS (`us-states`): putusan mahkamah agung dan pengadilan banding di seluruh 50 negara bagian dan DC, dari CourtListener | Putusan CourtListener nonaktif (`list_jurisdictions` menampilkannya sebagai tidak aktif). Pengadilan Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Distrik Columbia, Colorado, Connecticut, Ohio, Wyoming dan Delaware, serta putusan lama dari catatan Lexifina, tetap menjawab. |
| `WLM_NZ_LEGISLATION_KEY` | Selandia Baru: perundang-undangan dari Kantor Penasihat Hukum Parlemen (legislation.govt.nz), penerbit resmi | Selandia Baru tetap menjawab dari catatan Lexifina seperti sebelumnya (bukan penerbit resmi, dan bisa tertinggal) |
| `WLM_NZ_OPENLAW_KEY` | Putusan pengadilan Selandia Baru dari OpenLaw NZ (tidak resmi; ketentuan OpenLaw berlaku; penggunaan nonkomersial). Salinannya berakhir pada Januari 2024 (banding ACC di Pengadilan Distrik: Agustus 2019) | Putusan pengadilan Selandia Baru nonaktif. |
| `WLM_US_NY_KEY` | Perundang-undangan New York (NYS Laws) dari situs NY Senate Open Legislation, legislation.nysenate.gov | Undang-undang New York tetap dijawab dari catatan Lexifina (bukan penerbit resmi, dan bisa tertinggal darinya). |

Kunci bersifat opsional. Anda dapat menambahkannya nanti.

## Menambahkan kunci

**Dengan penginstal.** Setelah Fontes disiapkan, penginstal menawarkan untuk menambahkan kunci. Di Mac,
klik **Tambah kunci**, atau **Selesai** untuk melewati; di Windows, jawab pertanyaannya (tekan Enter
untuk melewati). Untuk menambahkan atau mengubah kunci nanti, jalankan **Add or change keys**:

- Mac: buka kembali aplikasi Fontes Installer dan pilih **Tambah atau ubah kunci**.
- Windows: buka menu Start, lalu **Fontes** → **Tambah atau ubah kunci**.

Ketikan disembunyikan. Untuk setiap kunci: tempelkan kunci, tekan Enter untuk mempertahankan yang sudah ada,
atau ketik `-` untuk menghapusnya. Kunci dimasukkan ke setiap aplikasi yang sudah memiliki Fontes.

**Dengan ekstensi Claude Desktop (.mcpb).** Buka Claude > Settings > Extensions > Fontes dan isi kolomnya.
Semua kolom bersifat opsional.

**Secara manual.** Tambahkan variabel ke blok `env` pada entri `fontes` di konfigurasi MCP aplikasi Anda:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

Mulai ulang aplikasi setelah setiap perubahan.

## Prancis: PISTE (gratis)

1. Buat akun di [piste.gouv.fr](https://piste.gouv.fr). Ini berarti menerima ketentuan PISTE (CGU).
2. Buka API > **Consentement CGU API**. Terima ketentuan untuk **JUDILIBRE** dan **Légifrance** (produksi).
3. Buat **aplikasi produksi**. `APP_SANDBOX` yang dibuat untuk Anda tidak dapat menjangkau produksi.
   Di bawah "Modifier l'application", centang **JUDILIBRE (production)** dan **Légifrance (production)**,
   lalu terapkan.
4. Buka tab **Authentification** aplikasi tersebut. Salin `client_id` dan `client_secret`.
5. Jalankan **Add or change keys** dan tempelkan keduanya.

Ketentuan, secara singkat:

- Data: Licence Ouverte / Etalab 2.0. Penggunaan ulang, termasuk penggunaan ulang komersial, diizinkan
  dengan atribusi.
- Jangan menerbitkan atau membagikan kredensial Anda. Beri tahu PISTE jika kredensial tersebut bocor.
- API Légifrance adalah layanan beta. Layanan ini dapat dihentikan sementara, dan memiliki kuota (per
  detik, menit, dan hari).
- Teks Légifrance bukan versi autentik. Hanya PDF Journal officiel yang ditandatangani yang autentik.
- Judilibre: jangan menggunakan nama hakim atau panitera untuk mengevaluasi, membandingkan, atau memprediksi
  pekerjaan mereka (Code de l'organisation judiciaire art. L111-13; merupakan tindak pidana).
- Judilibre: patuhi GDPR. Jangan mencoba mengidentifikasi ulang para pihak.

Kuota Anda ada di PISTE pada API Sélectionnées > Actions > Consulter les quotas.

## Amerika Serikat: api.data.gov (gratis)

1. Buka [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (kunci ditampilkan di layar)
   atau [api.data.gov/signup](https://api.data.gov/signup/) (kunci dikirim kepada Anda melalui email).
2. Masukkan nama dan email Anda. Kolom "how will you use it" bersifat opsional.
3. Salin kunci yang terdiri dari 40 karakter.
4. Jalankan **Add or change keys** dan tempelkan sebagai kunci AS.

Ketentuan, secara singkat:

- Dengan kunci Anda sendiri, govinfo mengizinkan hingga 36.000 permintaan per jam.
- Kami tidak menemukan ketentuan layanan khusus API (api.data.gov/terms/ tidak ada). Belum terverifikasi.
  Lihat [kebijakan govinfo](https://www.govinfo.gov/about/policies) dan
  [kebijakan privasi data.gov](https://data.gov/privacy-policy/).
- Simpan kunci itu untuk Anda sendiri.

## Pengadilan negara bagian AS: CourtListener (gratis)

CourtListener dikelola oleh [Free Law Project](https://free.law), organisasi nirlaba yang sejak 2010 mengumpulkan putusan pengadilan AS dan menyediakannya gratis untuk semua orang. Menurut hitungannya sendiri, CourtListener menyimpan lebih dari sembilan juta putusan. CourtListener bukan sumber resmi: pengadilan menerbitkan putusannya sendiri, dan CourtListener mengumpulkannya dari situs web pengadilan serta laporan hukum hasil pindaian. Setiap jawaban Fontes yang berasal darinya menyebutkan hal itu. Fontes tidak berafiliasi dengan Free Law Project.

1. Buat akun gratis di [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. Buka profil Anda dan salin token API Anda.
3. Jalankan **Add or change keys** dan tempelkan sebagai kunci CourtListener.

Ketentuan, secara singkat ([ketentuan lengkap](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- Token ini hanya milik Anda: jangan bagikan, gabungkan, atau jual kembali, dan jangan gunakan beberapa akun.
- Anda bertanggung jawab atas apa yang dilakukan aplikasi AI dengan token Anda.
- Jangan menyajikan analisis AI atas data mereka seolah-olah dibuat, didukung, atau diperiksa oleh Free Law Project.
- Akun gratis mengizinkan 5 permintaan per menit, 50 per jam, dan 125 per hari. Satu pencarian dihitung satu permintaan; membuka satu putusan dihitung dua. Keanggotaan Free Law Project menaikkan batasnya.
- CourtListener tidak menjamin keakuratan. Periksa putusan dengan salinan dari pengadilan sebelum Anda mengandalkannya.

## Selandia Baru: Kantor Penasihat Hukum Parlemen (gratis)

Dengan kunci ini, perundang-undangan Selandia Baru (undang-undang dan peraturan) dibaca dari penerbit resmi, legislation.govt.nz. Tanpa kunci, Selandia Baru tetap menjawab dari catatan Lexifina.

1. Kirim email ke contact@pco.govt.nz dengan nama Anda dan alasan Anda membutuhkan kunci (misalnya, "riset hukum dengan asisten AI").
2. Kunci dikirim lewat email. Kunci milik pengelola Fontes tiba dalam dua hari; itu bukan janji.
3. Dengan menggunakannya, Anda setuju dengan [ketentuan penggunaan API](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) PCO.
4. Jalankan **Add or change keys** dan tempelkan sebagai kunci Selandia Baru.

Ketentuan, singkatnya:

- Kunci bersifat pribadi: jangan pernah membagikannya, dan jangan menyertakannya dengan perangkat lunak untuk orang lain.
- Batasnya 10.000 permintaan per hari per kunci (direset tengah malam waktu Selandia Baru), dan 2.000 permintaan per alamat IP dalam 5 menit.
- Peraturan turunan yang diterbitkan oleh lembaga (bukan PCO) berasal dari layanan percobaan dan bisa tidak akurat atau tidak lengkap (klausul 8). Fontes mencantumkan instrumen tersebut beserta tautannya. Fontes hanya membaca teksnya jika teks itu ada di legislation.govt.nz, dan menyatakannya dengan peringatan; jika teksnya ada di situs lembaga, Fontes hanya menampilkan tautan dan tidak membacanya.
- Dengan kunci ini, Fontes juga membaca versi lama dari situs resmi: berikan `date` ke `get_legislation_provision`, `get_legislation_text` atau `get_legislation_toc`. `get_law_on_date` dan `get_law_history` tetap menggunakan catatan Lexifina.
- Kunci hanya dikirim ke `api.legislation.govt.nz` dan `www.legislation.govt.nz`, dalam header, melalui https. Kunci tidak dikirim ke alamat lain, bahkan setelah pengalihan.

## New York: Open Legislation (gratis)

New York memerlukan kunci gratis milik Anda sendiri. Dengan kunci ini, undang-undang New York (NYS Laws) dibaca dari situs NY Senate Open Legislation, legislation.nysenate.gov. Tanpa kunci, New York tetap menjawab dari catatan Lexifina.

1. Dapatkan kunci gratis milik Anda sendiri dari situs NY Senate Open Legislation (legislation.nysenate.gov).
2. Jalankan **Add or change keys** dan tempelkan sebagai kunci New York.

Yang perlu diketahui:

- Kunci dikirim dalam alamat web (query URL) ke legislation.nysenate.gov, satu-satunya metode yang didokumentasikan API tersebut. Kunci tidak dikirim ke alamat lain, bahkan setelah pengalihan.
- Pengelola Fontes membaca halaman ketentuan New York pada 2026-12-02 dan tidak menemukan apa pun yang membatasi penggunaan ini.

## Tempat kunci disimpan

- **Penginstal atau secara manual:** sebagai teks biasa di berkas konfigurasi MCP setiap aplikasi, di blok
  `env` pada entri `fontes`. Siapa pun yang dapat membaca berkas pengguna Anda dapat membaca kunci tersebut.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` atau `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **Ekstensi Claude Desktop (.mcpb):** Claude menyimpan kolom-kolom ini di pengaturannya dan melindunginya
  dengan penyimpanan aman sistem Anda (Keychain di Mac, Credential Manager di Windows).

Sebelum setiap perubahan, penginstal menyimpan salinan berkas konfigurasi di sebelahnya
(`<file>.fontes-backup-<time>`). Salinan yang dibuat setelah Anda menambahkan kunci juga berisi kunci
tersebut. Hapus salinan lama yang tidak Anda perlukan.

## Mengubah atau menghapus kunci

- Jalankan **Add or change keys**. Tempelkan kunci baru untuk menggantinya, atau ketik `-` untuk menghapusnya.
- Atau sunting blok `env` secara manual dan mulai ulang aplikasi.
- Menghapus instalasi Fontes menghapus seluruh entrinya, termasuk kunci. Salinan cadangan tidak dihapus.
- Jika suatu kunci bocor, gantilah juga di sumbernya: di PISTE, buat kredensial baru untuk aplikasi Anda;
  untuk api.data.gov, daftar untuk mendapatkan kunci baru.

## Pesan yang mungkin Anda lihat

| Pesan | Arti |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | Tidak ada kunci Prancis. Tambahkan kunci. |
| `Inactive: needs a free PISTE account. ...` (di `list_jurisdictions`) | Sama. |
| `PISTE refused the client credentials ...` | ID atau secret salah atau tidak lagi berlaku. Salin keduanya lagi dari tab Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | Aplikasi Anda tidak berlangganan API tersebut, atau Anda belum menerima ketentuannya. Lihat langkah 2 dan 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | Tidak ada kunci AS. Pencarian berfungsi untuk beberapa panggilan per hari. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | Kunci demo sudah habis. Tambahkan kunci Anda sendiri. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | Kuncinya salah, atau belum dikonfirmasi dari email. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | Kunci tidak ada, salah, atau dicabut. Salin lagi, atau tanyakan ke contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | Kunci berisi spasi atau karakter lain yang tidak boleh ada dalam kunci. Tempel ulang tanpa teks tambahan. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | Situs menolak permintaan. Fontes tidak mengakalinya; buka halaman di peramban. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | Tunggu sampai tengah malam waktu Selandia Baru. |

Nilai kosong dianggap sebagai tidak ada kunci.

## Izin (WLM_PERMITTED)

Ini bukan kunci API, dan penginstal tidak menetapkannya. **Tetapkan hanya jika Anda sendiri memegang izin
tersebut.**

Beberapa sumber nonaktif secara bawaan karena ketentuan tertulisnya melarang penggunaan otomatis
tanpa izin. Jika Anda memiliki izin dari penerbit, aktifkan suatu sumber dengan menambahkan kodenya ke
`WLM_PERMITTED`, dipisahkan koma, di blok `env`: `"WLM_PERMITTED": "in,de"`.

| Kode | Sumber |
|---|---|
| `az` | Azerbaijan: e-qanun.az (Kementerian Kehakiman) |
| `bh` | Bahrain: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | Kolombia: Función Pública, Gestor Normativo (peraturan perundang-undangan terkonsolidasi) |
| `de` | Jerman: NeuRIS (portal informasi hukum federal, layanan uji coba) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | Yunani: Percetakan Nasional, pencarian Lembaran Negara (search.et.gr) |
| `mu` | Mauritius: Mahkamah Agung (supremecourt.govmu.org) |
| `sg` | Singapura: putusan pengadilan (elitigation.sg) |

Tanpa izin, Fontes menyatakan: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
