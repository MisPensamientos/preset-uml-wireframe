# DESIGN — Wireframe SIKAP HSU

Arah visual: flat monochrome wireframe. Browser chrome dekoratif disetujui pengguna.
Dokumen ini menggantikan aturan sketsa/wired-elements sebelumnya.

## Token

- Page background: `#f3f4f6`
- Surface: `#ffffff`
- Ink: `#111111`
- Muted: `#4b5563`
- Faint text: `#6b7280`
- Border: `#d1d5db`; structural border: `#111111`
- Active navigation: `#e5e7eb`
- Hover surface: `#f9fafb`
- Typography: `Arial, Helvetica, sans-serif`
- Radius: `0` (maksimum 2 px untuk kontrol kecil)
- Shadow: none

## Shell

1. Browser chrome dekoratif: tiga titik monokrom dan URL field persegi.
2. App shell: sidebar 280 px + area konten.
3. Sidebar: brand, Dashboard, MASTER DATA, TRANSAKSI, LAPORAN & SISTEM.
4. Laporan hanya satu item nav: **Laporan & SIPD**.
5. Topbar: role, tautan publik, identitas pengguna.

## Laporan & SIPD

- Satu panel, bukan lima menu.
- Combobox jenis laporan berisi lima mode.
- Filter berubah sesuai mode.
- Preview report memakai kop, judul, periode, tabel, dan tanda tangan bila perlu.
- Unduh PDF/Excel hanya setelah preview siap.
- URL state: `?screen=screen-laporan&report=<mode>`.

## Aturan anti-slop

- Semua kontrol harus hidup dan memberi feedback.
- Tidak ada fake select, fake checkbox, atau link tanpa tujuan.
- Badge hanya status fungsional; metadata memakai teks biasa.
- Data contoh wajib diberi label “data simulasi”.
- Browser chrome adalah intentional exception yang disetujui pengguna.
