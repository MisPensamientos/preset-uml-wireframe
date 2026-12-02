# Preset UML & Wireframe Prototype

Repositori paket **Preset UML** (berbasis `.drawio` + generator Python) dan **Preset Wireframe Prototype** (HTML/CSS/JS *flat monochrome*). Dirancang agar pembuatan diagram UML dan prototipe antarmuka untuk laporan akademik, PKL, skripsi, maupun dokumentasi sistem dapat memakai standar ukuran, tipografi, notasi, dan tata letak yang konsisten tanpa mengatur ulang gaya satu per satu.

---

## Fungsi Utama

1. **Generator & Template UML Terstandar (`uml/preset/`)**
   - Menghasilkan file `.drawio` (editable di draw.io) sekaligus ekspor `.png` siap cetak untuk 5 jenis diagram: **Use Case**, **Activity**, **Flowchart Swimlane**, **Class**, dan **Sequence**.
   - Menjaga konsistensi lebar kanvas, ukuran font, ketebalan garis, jarak antar-simbol, dan panah ortogonal per jenis diagram melalui file token `*_preset.json`.
   - Menyediakan template `.drawio` siap duplikasi untuk pengeditan manual maupun contoh JSON spec lengkap untuk regenerasi otomatis.

2. **Preset & Prototipe Wireframe Flat Monochrome (`wireframe/`)**
   - Menyediakan kit wireframe ringan tanpa framework (`template.html`, `preset.css`, `preset.js`) bergaya monokrom datar dengan kontrol HTML native dan *browser chrome* dekoratif.
   - Mendukung navigasi antar-layar lewat query string (`?screen=...`), menu mobile responsif, form interaktif simulasi, serta pola satu hub **Laporan** (bukan menu terpisah).
   - Menyertakan contoh prototipe klik-aktif penuh (`wireframe/index.html`) dan dokumen panduan desain (`wireframe/DESIGN.md`).

---

## Struktur Repositori

```text
preset-uml-wireframe/
├── README.md
├── .gitignore
├── uml/
│   └── preset/
│       ├── README.md                  # Panduan teknis lengkap & aturan keterbacaan UML
│       ├── LOCKED.md                  # Panduan verifikasi integritas preset
│       ├── LOCK.sha256                # Checksum SHA-256 baseline preset UML
│       ├── preset.json                # Token Use Case Diagram
│       ├── diagram.json               # Contoh data Use Case Diagram
│       ├── generate_use_case.py       # Generator Use Case -> .drawio / .png
│       ├── use_case_template.drawio   # Template Use Case siap duplikasi
│       ├── activity_preset.json       # Token Activity Diagram
│       ├── activity_template.drawio   # Template Activity siap duplikasi
│       ├── flowchart_preset.json      # Token Flowchart Swimlane (notasi standar)
│       ├── flowchart_template.drawio  # Template Flowchart siap duplikasi
│       ├── generate_activity.py       # Renderer Activity & Flowchart -> .drawio / .png
│       ├── class_preset.json          # Token Class Diagram
│       ├── class_diagram.json         # Contoh data Class Diagram (kelas & relasi)
│       ├── generate_class.py          # Generator Class Diagram -> .drawio / .png
│       ├── class_template.drawio      # Template Class Diagram siap duplikasi
│       ├── sequence_preset.json       # Token Sequence Diagram
│       ├── sequence_*.json            # 7 contoh spec Sequence Diagram
│       ├── generate_sequence.py       # Generator Sequence Diagram -> .drawio / .png
│       └── layouts/                   # Layout eksplisit JSON untuk Activity & Flowchart
└── wireframe/
    ├── DESIGN.md                      # Aturan token warna, shell, dan anti-slop
    ├── index.html                     # Contoh wireframe prototype klik-aktif lengkap
    └── preset/
        ├── README.md                  # Panduan detail preset wireframe
        ├── template.html              # Shell wireframe siap salin untuk proyek baru
        ├── preset.css                 # Token CSS & komponen flat monochrome
        ├── preset.js                  # Navigasi layar, drawer mobile, toast, form simulasi
        ├── wireframe_preset.json      # Spesifikasi token & komponen dalam format JSON
        └── preview.png                # Pratinjau template pada lebar 1240 px
```

---

## Prasyarat

- **Python 3.10+** — untuk menjalankan seluruh skrip `generate_*.py`.
- **draw.io Desktop** (opsional, untuk ekspor `--png` pada Use Case, Class, dan Sequence) — set variabel lingkungan `DRAWIO_EXE` ke path executable `draw.io.exe` / `drawio`.
- **Google Chrome atau Microsoft Edge** (opsional, untuk ekspor `--png` pada Activity & Flowchart) — `generate_activity.py` merender SVG via browser headless (set `CHROME_EXE` jika lokasi tidak standar).
- **Browser modern** — untuk membuka dan menguji wireframe (`template.html` atau `index.html`).

---

## Instruksi Penggunaan

### 1. Menggunakan Preset UML (`uml/preset/`)

Masuk terlebih dahulu ke direktori `uml/preset`:

```bash
cd uml/preset
```

#### Ringkasan Jenis Diagram & Lebar Kanvas Standar

| Jenis Diagram | Lebar Kanvas | File Preset | Generator | Template Manual |
| --- | ---: | --- | --- | --- |
| Use Case | 900 px | `preset.json` | `generate_use_case.py` | `use_case_template.drawio` |
| Activity | 1200 px | `activity_preset.json` | `generate_activity.py` | `activity_template.drawio` |
| Flowchart Swimlane | 2600 px | `flowchart_preset.json` | `generate_activity.py` | `flowchart_template.drawio` |
| Class | 3404,8 px | `class_preset.json` | `generate_class.py` | `class_template.drawio` |
| Sequence | 2600 px | `sequence_preset.json` | `generate_sequence.py` | — (berbasis JSON spec) |

> **Prinsip kanvas:** Lebar kanvas dikunci seragam **per jenis UML**, sedangkan tinggi otomatis mengikuti isi agar tidak ada ruang kosong berlebih dan font tidak perlu diperkecil.

#### Perintah Generator

1. **Use Case Diagram**
   ```bash
   python generate_use_case.py --out output/use_case_diagram.drawio
   # Dengan ekspor PNG 2x (butuh draw.io Desktop):
   python generate_use_case.py --out output/use_case_diagram.drawio --png --drawio "$DRAWIO_EXE"
   ```

2. **Activity Diagram**
   ```bash
   python generate_activity.py --spec layouts/activity_login.json --out output/activity_login.drawio
   # Dengan ekspor PNG 2x (headless Chrome/Edge):
   python generate_activity.py --spec layouts/activity_login.json --out output/activity_login.drawio --png
   ```

3. **Flowchart Swimlane**
   ```bash
   python generate_activity.py --preset flowchart_preset.json \
     --spec layouts/flowchart_usulan_sistem.json \
     --out output/flowchart_usulan_sistem.drawio --png
   ```

4. **Class Diagram**
   ```bash
   python generate_class.py --spec class_diagram.json --out output/class_diagram.drawio
   # Dengan ekspor PNG 1x:
   python generate_class.py --spec class_diagram.json --out output/class_diagram.drawio --png --scale 1 --drawio "$DRAWIO_EXE"
   ```

5. **Sequence Diagram**
   ```bash
   python generate_sequence.py --spec sequence_login.json \
     --out output/sequence_login.drawio --png --scale 1 --drawio "$DRAWIO_EXE"
   ```

#### Menggunakan Preset UML untuk Proyek Baru

- **Via Generator (disarankan):** Salin salah satu file spec JSON (`diagram.json`, `layouts/activity_*.json`, `layouts/flowchart_*.json`, `class_diagram.json`, atau `sequence_*.json`), ubah daftar aktor/node/kelas/pesan sesuai sistem baru, lalu jalankan perintah generator di atas tanpa mengubah file `*_preset.json`.
- **Via draw.io Manual:** Duplikasi file `*_template.drawio`, buka di draw.io Desktop/Web, lalu ubah teks dan simbol dengan mempertahankan gaya kanvas yang ada.

Detail struktur JSON, aturan panah ortogonal, dan rumus keterbacaan font cetak tersedia di [uml/preset/README.md](uml/preset/README.md).

---

### 2. Menggunakan Preset Wireframe (`wireframe/`)

#### Token Visual Inti

- **Gaya:** *Flat monochrome* — latar `#f3f4f6`, permukaan `#ffffff`, teks utama `#111111`, teks sekunder `#4b5563`, garis batas 1 px `#d1d5db` / `#111111`.
- **Tipografi:** `Arial, Helvetica, sans-serif` (tanpa font tulisan tangan).
- **Bentuk:** Sudut tajam (`border-radius: 0`), tanpa `box-shadow`, tanpa ikon dekoratif/emoji, memakai kontrol HTML native (`input`, `select`, `textarea`, `checkbox`, `button`).
- **Shell:** Kanvas desktop `1240 px`, sidebar `280 px`, *browser chrome* dekoratif `42 px`, serta pola satu panel **Laporan** dengan pemilih jenis laporan.

#### Cara Memakai untuk Proyek Baru

1. Salin `wireframe/preset/template.html`, `wireframe/preset/preset.css`, dan `wireframe/preset/preset.js` ke folder proyek baru Anda.
2. Buka `template.html` langsung di browser (tidak membutuhkan build tools atau server khusus).
3. Gunakan parameter URL untuk langsung melompat ke layar tertentu:
   ```text
   wireframe/preset/template.html?screen=screen-dashboard
   wireframe/preset/template.html?screen=screen-report&report=kapitalisasi
   ```
4. Ganti isi layar dan data contoh (pertahankan label **data simulasi** pada data contoh) serta pastikan setiap tombol/form memiliki aksi atau umpan balik nyata.
5. Uji tampilan pada lebar desktop `1240 px` (tanpa *horizontal overflow*) dan mobile `390 px` (menu drawer dapat dibuka dan ditutup dengan tombol `Esc`).

Untuk melihat contoh implementasi prototipe lengkap, buka [wireframe/index.html](wireframe/index.html) di browser. Panduan lengkap tersedia di [wireframe/preset/README.md](wireframe/preset/README.md) dan [wireframe/DESIGN.md](wireframe/DESIGN.md).

---

## Dokumentasi Lanjutan

- [Panduan Lengkap Preset UML](uml/preset/README.md)
- [Status Kunci & Verifikasi Checksum UML](uml/preset/LOCKED.md)
- [Panduan Lengkap Preset Wireframe](wireframe/preset/README.md)
- [Aturan Desain & Anti-Slop Wireframe](wireframe/DESIGN.md)
