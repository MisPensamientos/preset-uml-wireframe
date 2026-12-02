# Preset Wireframe SIKAP HSU

Status: **siap dipakai**
Jenis: **preset wireframe**
Bukan preset UML. Folder ini tidak mengubah, menyalin, atau meregenerasi
`laporan-pkl/uml/preset/`.

Preset ini merangkum arah desain wireframe terbaru: flat monokrom,
sans-serif, border 1 px, sudut tajam, tanpa shadow, kontrol HTML native, dan
browser chrome dekoratif sebagai intentional exception.

## Isi folder

| File | Fungsi |
|---|---|
| `template.html` | Shell lengkap: browser chrome, sidebar, topbar, login, dashboard, form master, form input, pusat laporan |
| `preset.css` | Token dan komponen visual: warna, tipografi, layout, tabel, form, report sheet, responsive |
| `preset.js` | Navigasi layar, mobile menu, Escape, toast, login simulasi, form submit/reset, pemilih laporan |
| `wireframe_preset.json` | Spesifikasi token, komponen, layar contoh, aturan anti-slop, dan cara pakai |
| `preview.png` | Tangkapan layar 1240 px dari template |
| `README.md` | Dokumen ini |

## Token inti

| Token | Nilai |
|---|---|
| Page background | `#f3f4f6` |
| Surface | `#ffffff` |
| Ink / teks utama | `#111111` |
| Muted | `#4b5563` |
| Faint | `#6b7280` |
| Border | `#d1d5db` |
| Structural border | `#111111` |
| Active nav | `#e5e7eb` |
| Hover | `#f9fafb` |
| Radius | 0 px |
| Border width | 1 px |
| Font | `Arial, Helvetica, sans-serif` |
| Sidebar | 280 px pada kanvas 1240 px |
| Browser chrome | 42 px |
| Breakpoint | 980 px dan 660 px |

## Pola shell

1. Browser chrome dekoratif: tiga titik monokrom, URL field persegi, tiga garis menu.
2. App shell: sidebar 280 px dan area konten.
3. Sidebar: brand, Dashboard, grup `MASTER DATA`, `TRANSAKSI`, `LAPORAN & SISTEM`, identitas pengguna, dan Keluar.
4. Topbar: konteks halaman, menu mobile, tautan publik, dan role pengguna.
5. Konten: header halaman, kartu putih bergaris, KPI, tabel, form, dan report sheet.
6. Laporan: satu panel **Pusat Laporan & SIPD**, bukan lima menu output terpisah.

## Cara pakai

1. Salin `template.html`, `preset.css`, dan `preset.js` ke folder wireframe baru.
2. Buka `template.html`; gunakan `?screen=screen-dashboard` untuk langsung ke dashboard.
3. Ganti contoh layar dan data simulasi dengan modul yang sedang dirancang.
4. Pertahankan token, browser chrome, dan pola sidebar.
5. Setiap kontrol baru harus punya navigasi, aksi, atau handler form.
6. Uji desktop 1240 px dan mobile 390 px sebelum diserahkan.

Contoh membuka langsung:

```text
laporan-pkl/wireframe/preset/template.html?screen=screen-dashboard
laporan-pkl/wireframe/preset/template.html?screen=screen-report&report=kapitalisasi
```

## Aturan yang dipertahankan

- Tidak ada shadow, gradient, atau sudut membulat dekoratif.
- Tidak ada ikon dekoratif atau emoji.
- Status memakai teks persegi, bukan badge/pil.
- Data contoh wajib diberi label **data simulasi**.
- Browser chrome dipertahankan sebagai pengecualian anti-slop yang disetujui.
- Navigasi aktif memakai `aria-current="page"`.
- Menu mobile memakai tombol native dan bisa ditutup dengan Escape.
- Semua tombol, form, dan pemilih laporan memberi umpan balik.
- Pemilih laporan mengganti judul, deskripsi, kode, dan tabel pratinjau.

## Batas preset

Preset ini adalah **lapisan visual dan pola interaksi**, bukan aplikasi produksi.
Data, endpoint, autentikasi, ekspor PDF/Excel, dan aturan bisnis tetap harus
diimplementasikan di aplikasi sebenarnya. Tombol unduh hanya memberi umpan balik
prototipe; tidak membuat berkas palsu.

## Verifikasi

- HTML dan CSS tidak memakai `wired-elements`, Patrick Hand, atau graph paper.
- JavaScript lolos `node --check`.
- Uji desktop 1240 px tidak menghasilkan horizontal overflow.
- Uji mobile 390 px memakai menu yang benar-benar bisa dibuka.
- Semua kontrol yang terlihat mempunyai handler.
- `preview.png` dibuat dari `template.html` pada lebar 1240 px.

## Hubungan dengan preset UML

Tidak ada. Preset UML tetap di `laporan-pkl/uml/preset/` dan statusnya tetap
FROZEN. Folder ini hanya untuk wireframe.
