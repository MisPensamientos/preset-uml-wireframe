# UML Preset — SIKAP HSU

Preset ini adalah versi paket dari arah desain yang sudah disetujui untuk use case,
activity, class, sequence, dan flowchart. Tujuannya agar laporan berikutnya bisa
menghasilkan diagram dengan gaya yang sama tanpa mengatur ulang ukuran, font,
gap, dan arrow satu per satu.

Aturan kanvas mengikuti prinsip **konsisten per jenis UML**, bukan konsisten
lintas jenis. Lebar kanvas menjadi identitas skala suatu jenis; tinggi kanvas
mengikuti isi pembahasan dan tidak diisi ruang kosong.

## Isi folder

| File | Fungsi |
|---|---|
| `preset.json` | Token desain use case: kanvas, container, kolom, font, warna, gap, stroke |
| `diagram.json` | Data use case untuk satu laporan: aktor, use case, urutan baris |
| `generate_use_case.py` | Generator use case `.drawio` dari `diagram.json` + `preset.json` |
| `use_case_template.drawio` | Contoh use case approved; bisa diduplikasi manual di draw.io |
| `activity_preset.json` | Token dan aturan activity: frame, divider, font, start/end |
| `activity_template.drawio` | Contoh activity approved (`activity_login`); duplikasi untuk activity baru |
| `generate_activity.py` | Renderer activity dan flowchart dari layout JSON eksplisit |
| `class_preset.json` | Token desain class diagram: font, kotak, warna, arrow, gap |
| `class_diagram.json` | Data 10 kelas, 17 relasi, dan waypoint class diagram SIKAP HSU |
| `generate_class.py` | Generator class diagram `.drawio` dari `class_diagram.json` + `class_preset.json` |
| `class_template.drawio` | Contoh class diagram approved; duplikasi untuk class diagram baru |
| `sequence_preset.json` | Token sequence diagram: participant, activation, arrow, font |
| `sequence_login.json` dan `sequence_*.json` | Spec participant dan message tujuh sequence diagram |
| `generate_sequence.py` | Generator sequence diagram `.drawio` dari spec interaksi |
| `flowchart_preset.json` | Token dan aturan flowchart swimlane notasi standar: terminator `Mulai`/`Selesai`, process persegi, input/output jajar genjang, manual operation trapesium, decision belah ketupat |
| `flowchart_template.drawio` | Template flowchart swimlane dengan semua simbol notasi standar; duplikasi untuk flowchart baru |
| `layouts/flowchart_*.json` | Layout eksplisit flowchart sistem berjalan, usulan, dan template |

Acuan desain: `../design-uml.md`. Untuk angka preset yang berlaku saat ini,
gunakan README ini dan file `*_preset.json`; beberapa metrik keluaran di
`design-uml.md` adalah catatan baseline lama dan tidak boleh diubah menjadi
desain baru tanpa persetujuan.

## Kebijakan ukuran kanvas per jenis UML

| Jenis | Lebar acuan | Tinggi | Sumber tinggi |
|---|---:|---|---|
| Use case | 900 px | otomatis | container + margin; bertambah per baris use case |
| Activity | 1200 px | mengikuti isi | frame/node bawah + margin layout |
| Class | 3404,8 px | otomatis | `max(class bottom)` + 200 px |
| Sequence | 2600 px | otomatis | pesan terakhir + 48 px; lifeline kosong dipotong |
| Flowchart | 2600 px | otomatis | frame/node terakhir + margin layout |

Aturan yang mengikat:

- **Lebar per jenis** wajib sama untuk semua diagram sejenis dalam satu laporan.
  Use case tetap 900 px, activity tetap 1200 px, class tetap 3404,8 px, sequence
  tetap 2600 px. Jangan menyamakan lebar use case dengan lebar class.
- **Tinggi mengikuti isi**. Diagram dengan lebih banyak baris/aksi/kelas/pesan
  boleh lebih tinggi; jangan menambah tinggi kosong hanya agar semua gambar
  sejenis terlihat sama tinggi.
- **Antar jenis boleh berbeda**. Perbedaan lebar/tinggi antar UML bukan
  inkonsistensi; yang salah adalah menyeragamkan semuanya menjadi satu kanvas.
- Jika isi benar-benar membutuhkan lebar baru, ubah profil lebar untuk **seluruh
  diagram jenis itu** dan catat perubahan di laporan. Jangan mengubah satu
  diagram saja.
- Jangan mengecilkan font untuk memaksa isi masuk. Ringkas teks, pecah baris,
  atau pecah diagram; keputusan desain yang sudah approved tidak diubah oleh
  preset ini.
- Isi teks tidak boleh diubah maknanya. Pemenggalan baris, pemadatan label, dan
  penggabungan aksi sistem diperbolehkan; nama aktor/use case/kelas/atribut/
  pesan tidak boleh diganti.
- Preset tidak menimpa `gambar/` atau `Laporan.pdf`. Penggantian gambar tetap
  menunggu persetujuan dan verifikasi visual pemilik laporan.

Nilai kebijakan ini tersedia sebagai `canvas_policy` di setiap preset JSON.

## Pakai cepat

Dari folder ini:

```bash
python generate_use_case.py --out ../drawio/use_case_diagram.drawio
```

Ekspor PNG 2× (butuh draw.io Desktop):

```bash
export DRAWIO_EXE="/path/ke/draw.io.exe"
python generate_use_case.py --out ../drawio/use_case_diagram.drawio --png --drawio "$DRAWIO_EXE"
```

Atau langsung tanpa `--out`, mengikuti `output` di `diagram.json`:

```bash
python generate_use_case.py --png --drawio "$DRAWIO_EXE"
```

Hasil default: `use_case_diagram.drawio` dan `use_case_diagram.png` di folder ini.

## Activity diagram

Baseline yang sudah approved: `activity_template.drawio` (Activity Login).
Semua activity memakai profil standar yang sama:

| Token | Nilai |
|---|---|
| Lebar kanvas | 1200 px |
| Font aksi/decision | 34 px |
| Font label cabang | 28 px |
| Frame | x=40, lebar 1120 |
| Divider | x=520 |
| Lane | kiri 480, kanan 640 |
| Aksi | kiri 420, kanan 560 |
| Start/end | 56 × 56 |
| Decision | 320 × 160 |
| Stroke | 2 |
| Gap antar-aksi | 32 px (linear); 40 px di area branch |
| Gap start→aksi pertama | 34 px |
| Gap aksi terakhir→end | 48 px |
| Batang lurus sebelum arrowhead | minimal 24 px |

Catatan: `activity_usulan_shs` juga memakai gap 32 px setelah dua pasang aksi sistem
digabung; ini menjaga diagram tetap satu halaman.

Aturan yang harus diikuti:

- Satu frame luar; lane dipisah garis vertikal yang menyambung dari atas ke bawah.
- **Start wajib punya edge keluar ke aksi pertama.** Jangan hanya menaruh simbol start.
- **Batang lurus terakhir sebelum arrowhead minimal 24 px.** Jangan menaruh arrowhead
  langsung di dekat belokan siku. Arrowhead tidak boleh menempel pada garis decision.
- **Label `Tidak`/`Ya` harus berada di ruang kosong tepat di samping panah cabang**
  yang diberi nama—di atas garis untuk cabang horizontal, di sisi kanal yang lapang
  untuk cabang vertikal. Jangan menaruh label di sudut lane atau jauh dari arrow.
  Label di luar diamond, tidak menimpa shape/garis, dan harus muat; jika kanal sempit,
  geser target/aksi berikutnya atau kecilkan font label (minimum 7 pt) tanpa
  mengecilkan font aksi.
- Satu simbol start dan satu simbol end. Jika ada beberapa cabang terminal, semua
  cabang bertemu di end yang sama.
- End ditempatkan di tengah lane kanan (x=840); start di tengah lane kiri (x=280).
- Aksi rounded rectangle, decision diamond, panah ortogonal, tanpa judul gambar.
- Lebar kanvas activity selalu 1200 px; tinggi mengikuti frame/node paling bawah
  ditambah margin, bukan tinggi kosong yang disamakan dengan UML lain.
- Font 34 px pada kanvas 1200 menghasilkan ±11,2 pt saat dicetak 14 cm.
- Label dipadatkan maksimal 2–4 baris; tidak boleh ada label yang menyentuh tepi shape.
- Label wajib muat di dalam shape. Periksa dengan metrik font sebelum ekspor.

Layout final semua activity tersimpan di `layouts/` dan bisa diregenerasi:

```bash
python generate_activity.py --spec layout.json --out ../drawio/activity_baru.drawio
python generate_activity.py --spec layout.json --out ../drawio/activity_baru.drawio --png --drawio "$DRAWIO_EXE"
```

Struktur minimal `layout.json`:

```json
{
  "canvas": {"width": 1200, "height": 1500},
  "frame": {"x": 40, "y": 30, "width": 1120, "height": 1410},
  "dividers": [520],
  "headers": [
    {"label": "Admin / Verifikator BKAD", "x": 40, "width": 480},
    {"label": "Sistem", "x": 520, "width": 640}
  ],
  "nodes": [
    {"id": "start", "type": "start", "x": 252, "y": 90, "w": 56, "h": 56},
    {"id": "a1", "type": "action", "text": "Aksi", "x": 70, "y": 180, "w": 420, "h": 100},
    {"id": "end", "type": "end", "x": 812, "y": 1400, "w": 56, "h": 56}
  ],
  "edges": [
    {"id": "e1", "source": "start", "target": "a1", "exit": [0.5, 1], "entry": [0.5, 0]},
    {"id": "e2", "source": "a1", "target": "end", "exit": [0.5, 1], "entry": [0.5, 0], "points": [[280, 1320], [840, 1320]]}
  ]
}
```

`exit`/`entry` memakai fraksi 0–1 pada shape sumber/tujuan. `points` berisi waypoint
`[[x,y], ...]` untuk panah siku; tanpa `points` berarti garis lurus.

## Flowchart

Baseline flowchart adalah dua diagram swimlane: `flowchart_sistem_berjalan` (3 lane)
dan `flowchart_usulan_sistem` (4 lane). Layout eksplisit tersimpan di
`layouts/flowchart_sistem_berjalan.json` dan `layouts/flowchart_usulan_sistem.json`.

| Token | Nilai |
|---|---|
| Lebar kanvas | 2600 px (sama untuk semua flowchart) |
| Font proses | 66 px (±10,8 pt pada 15 cm) |
| Font label cabang | 56 px (±9,2 pt pada 15 cm) |
| Font header lane | 56 px |
| Frame | x=40, y=30, lebar 2520 |
| Header lane | 100 px untuk satu baris; 160 px bila header dua baris |
| Proses | persegi (`rounded=0`), bukan rounded rectangle |
| Decision | 420 × 220 px dasar; minimum mengikuti panjang teks (contoh 740 × 304 px) |
| Start/end | 80 × 80 px; end di tengah lane terakhir |
| Stroke | 2 px |
| Gap linear/branch | 32/40 px |
| Batang lurus sebelum arrowhead | minimal 24 px |
| Cetak | 15 cm pada DOCX portrait |

Aturan flowchart:

- Satu frame luar; divider lane menyambung penuh dari header sampai frame bawah.
- Satu start dan satu end; semua cabang terminal bertemu di end yang sama.
- Proses persegi, decision diamond, edge ortogonal siku 90°, tanpa diagonal.
- Label `Ya`/`Tidak` ditempatkan di ruang kosong **dekat panah cabang** (bukan
  di sudut lane), di luar diamond, dan tidak menimpa garis; label harus muat.
  Label cabang boleh memakai font lebih kecil dari label proses, minimum 7 pt.
- Tidak ada edge yang menembus proses, decision, atau label lain.
- Label boleh dipadatkan, tetapi nama aktor, keputusan, dan istilah domain tidak
  boleh diubah. Jangan mengecilkan font atau memakai landscape untuk memaksa isi.
- Tinggi mengikuti isi; flowchart sistem berjalan dan usulan boleh berbeda tinggi.

Perintah:

```bash
python generate_activity.py --preset flowchart_preset.json \
  --spec layouts/flowchart_sistem_berjalan.json \
  --out ../drawio/flowchart_sistem_berjalan.drawio --png
python generate_activity.py --preset flowchart_preset.json \
  --spec layouts/flowchart_usulan_sistem.json \
  --out ../drawio/flowchart_usulan_sistem.drawio --png
python generate_activity.py --preset flowchart_preset.json \
  --spec layouts/flowchart_template.json \
  --out flowchart_template.drawio
```

Tipe node yang dikenali renderer: `action` (process persegi), `io` (jajar
genjang, masukan/keluaran data), `manual` (trapesium, langkah manual), `decision`
(belah ketupat), `start`/`end` (terminator stadium berlabel `Mulai`/`Selesai`),
dan `label` (teks `Ya`/`Tidak`, 46 px, halo putih agar garis tidak menembus huruf).

Renderer menulis SVG sendiri (tidak memerlukan CLI draw.io): Chrome/Edge headless
merender PNG 2× lalu menambahkan margin putih 16 px. Berkas `.drawio` tetap
dihasilkan untuk pengeditan manual di draw.io.
Ini menghindari pemotongan frame pada ekspor PNG langsung draw.io. Set
`CHROME_EXE` bila Chrome/Edge tidak berada di lokasi standar.

## Class diagram

Baseline yang sudah approved: `class_template.drawio` (class diagram 10 kelas
SIKAP HSU). Profil standar:

| Token | Nilai |
|---|---|
| Kanvas | 3404,8 × 5247,8 px |
| Margin kanan | 120 px |
| Font isi/tabel | 66 px (±7,7 pt pada 14 cm) |
| Font judul kelas | 72 px (±8,4 pt), bold, center |
| Font multiplicity | 30 px |
| Line-height metrik | 86 px |
| Lebar kotak kelas | 800 px |
| Inner text | 770 px |
| Gap antar-kelas | ±365 px horizontal dan vertikal |
| Stroke | 2 px |
| Arrowhead | `open`, `endSize=18` |
| Ekspor PNG | 1× + border 8 px → 3461 × 5266 px |
| Tinggi cetak | ±21,3 cm pada lebar 14 cm |
| Keterbacaan | mengikuti `readability` adaptif; font isi ±7,7 pt dan judul ±8,4 pt pada 14 cm |

Aturan class diagram:

- Satu kotak per kelas dengan tiga kompartemen: nama, atribut, metode.
- Nama kelas panjang dipecah menjadi array `title`, misalnya
  `["UsulanTambah", "Rekening"]`.
- Atribut FK panjang dipecah pada `_` agar tetap di dalam kotak; jangan
  mengecilkan font di bawah 66 px untuk memaksa satu baris.
- Relasi memakai garis ortogonal siku 90°; `points` berisi waypoint siku,
  tanpa segmen diagonal, maksimal tiga belokan, dan segmen tidak boleh
  bertumpuk dengan relasi lain.
- Arrowhead tidak boleh menempel pada belokan; sediakan batang lurus minimal
  24 px sebelum arrowhead.
- Tidak ada edge yang menembus kotak kelas atau label relasi lain.
- Multiplicity diletakkan di luar kotak, di kedua ujung relasi; label tidak
  boleh masuk kotak atau saling bertumpuk.
- `1..10` berarti satu usulan memiliki 1 sampai 10 baris rekening; `0..*`
  berarti boleh kosong sampai banyak.
- Tidak ada judul gambar; caption ditulis di laporan.

Struktur minimal `class_diagram.json`:

```json
{
  "canvas": {"width": 3404.8},
  "classes": [
    {
      "name": "Skpd",
      "x": 40,
      "y": 60,
      "title": ["Skpd"],
      "attributes": ["+id:int[PK]", "+kode_skpd:string"],
      "methods": ["+Simpan/Edit/Hapus()", "+Cetak()"]
    }
  ],
  "edges": [
    {
      "id": "rel1",
      "source": "Skpd",
      "target": "User",
      "exit": [1, 0.3554],
      "entry": [0, 0.2935],
      "points": [],
      "multiplicity": ["1", "0..*"]
    }
  ]
}
```

Koordinat kelas dan waypoint bersifat eksplisit seperti layout activity. Jika
jumlah atribut berubah sehingga tinggi kotak berubah, sesuaikan `y` kelas di
bawahnya dan waypoint relasi; generator tidak menumpuk kolom secara otomatis.

Perintah:

```bash
python generate_class.py --spec class_diagram.json --out ../drawio/class_diagram.drawio
python generate_class.py --spec class_diagram.json --out ../drawio/class_diagram.drawio \
  --png --scale 1 --drawio "$DRAWIO_EXE"
```

Generator ini sudah diverifikasi pada baseline class diagram. Setelah kanvas,
gap, atau routing diubah, hasil generator **tidak otomatis** sama dengan gambar
di `gambar/`; sinkronkan gambar laporan hanya setelah perubahan disetujui.

## Sequence diagram

Sequence diagram mengikuti contoh `contoh_uml/contoh_uml_sequence.png`:
aktor stick figure di kiri, kotak participant di atas, lifeline putus-putus,
activation bar tipis, pesan sinkron solid, dan pesan balasan putus-putus.

Spec yang tersedia:

- `sequence_login.json`
- `sequence_master_kapitalisasi.json`
- `sequence_usulan_shs.json`
- `sequence_tambah_rekening.json`
- `sequence_verifikasi_teknis.json`
- `sequence_persetujuan_kabid.json`
- `sequence_laporan_sipd.json`

Token utama ada di `sequence_preset.json`: lebar kanvas 2600 px; tinggi
dipotong mengikuti pesan terakhir (PNG 2602 × tinggi aktual, ekspor 1×),
participant header 400 px, font 56 px, activation bar 14 px, dan arrowhead
18 px. Spec menentukan participant, message, serta perintah
`activate`/`deactivate` per message; activation bar dihitung dari perintah
tersebut, bukan ditebak dari arah panah.

Aturan sequence yang dikunci di `sequence_preset.json`:

- Layout horizontal; participant berjajar ke samping, bukan ke bawah.
- Label aktor center di bawah simbol; label message berada di dalam rentang
  lifeline sumber–tujuan.
- Tinggi mengikuti pesan terakhir; lifeline kosong dipotong, tidak ada ruang
  bawah yang tidak terpakai.
- Tidak ada label yang keluar shape/kanvas, menabrak activation bar, atau
  bertumpuk dengan label lain.
- Identifier panjang dipecah pada `camelCase`, `_`, atau `-`; jangan
  mengecilkan font.
- Label self-message tidak boleh menabrak lifeline/activation bar.
- Lebar kanvas sequence sama untuk semua sequence diagram; tinggi boleh
  berbeda mengikuti isi. Semua sequence memakai lebar 2600 px dan font 56 px.
- Gunakan halaman portrait di DOCX; jangan memindahkan sequence ke landscape.
- Gunakan fragmen `alt` untuk decision activity: login (`Kredensial valid & aktif?`), verifikasi teknis (`Syarat teknis terpenuhi?`), dan persetujuan Kabid (`Disetujui Kabid?`). Cabang `Tidak` dan `Ya` harus terlihat sebagai operand terpisah.
- Jangan mengubah semantik pesan. Redaksi boleh diringkas selama aktor, aksi,
  endpoint, validasi, dan data penting tetap tersurat.

### Konsistensi Activity–Sequence

Label Activity Diagram dan Sequence Diagram **tidak harus sama**. Activity
memakai action/guard; sequence memakai message. Yang wajib konsisten adalah
makna, aktor/lifeline, urutan langkah, keputusan, dan istilah domain. Jangan
menyalin kalimat activity yang panjang ke sequence; petakan langkahnya.

Aturan praktis:

- Setiap aktor pada activity harus muncul sebagai actor/lifeline pada sequence.
- Setiap aksi activity yang melewati batas sistem harus mempunyai padanan
  message atau self-message; detail implementasi boleh ditambahkan di sequence.
- Decision/guard activity harus sesuai dengan `alt`/`opt` sequence. Jika
  sequence hanya menampilkan alur utama, tuliskan cakupannya pada caption.
- Satu sequence boleh mencakup dua activity (misalnya verifikasi teknis dan
  persetujuan Kabid); jelaskan penggabungan itu, jangan memaksakan label sama.
- Gunakan matriks pemetaan pada bagian pemetaan di laporan; teks label tidak
  perlu identik.

Catatan implementasi: label aktor, pemecahan identifier, dan clamp label
self-message saat ini diterapkan di `generate_sequence.py`; `rules` di preset
mencatat policy yang harus dipertahankan. Jangan mengubah nilai visual baseline
yang sudah approved hanya untuk mengubah implementasi internal.

Struktur message:

```json
{
  "from": "user",
  "to": "view",
  "type": "sync",
  "text": "Buka halaman login SIKAP HSU",
  "activate": ["view"],
  "deactivate": []
}
```

`type` berisi `sync`, `return`, atau `self`. `initial_active` dipakai untuk
aktor yang aktif dari awal. Label dibungkus otomatis sesuai jarak lifeline;
label tidak boleh menabrak activation bar atau label lain.

Perintah:

```bash
python generate_sequence.py --spec sequence_login.json \
  --out ../drawio/sequence_login.drawio --png --scale 1 --drawio "$DRAWIO_EXE"
```

Gambar sumber berada di `../drawio/`; gambar di `gambar/` hanya ditimpa setelah
disetujui. Preset diperbarui untuk laporan berikutnya tanpa mengubah desain UML
yang sudah approved.

## Keterbacaan: aturan adaptif kanvas

Font yang tersimpan di preset adalah **piksel pada kanvas**, bukan titik cetak.
Keterbacaan tidak ditentukan oleh satu angka 11 pt yang dipaksakan ke semua
diagram; keterbacaan mengikuti **rasio font terhadap lebar kanvas** dan lebar
cetak aktual.

```text
font_ratio = font_px / lebar_kanvas_px
pt efektif = font_ratio × lebar_cetak_cm × 28,3465
```

Nilai saat ini pada lebar acuan 14 cm:

| Jenis | Font | Lebar kanvas | Font ratio | Pt efektif @14 cm | Lebar disarankan untuk minimum 7 pt |
|---|---:|---:|---:|---:|---:|
| Activity | 34 px | 1200 px | 0,0283 | ±11,2 pt | 14 cm |
| Use case | 22 px | 900 px | 0,0244 | ±9,7 pt | 14 cm |
| Class — isi | 66 px | 3404,8 px | 0,0194 | ±7,7 pt | 14 cm |
| Class — judul | 72 px | 3404,8 px | 0,0211 | ±8,4 pt | 14 cm |
| Sequence | 56 px | 2600 px | 0,0215 | ±8,5 pt | 14 cm |

Cara membaca tabel:

- Activity, use case, class, dan sequence sudah berada di atas minimum 7 pt
  pada 14 cm. Sequence sekarang ±8,5 pt karena kanvas dipadatkan ke 2600 px
  dan font dinaikkan ke 56 px; pesan diringkas agar tetap 1–3 baris.
- Sequence **tidak** dipindahkan ke halaman landscape. Semua sequence memakai
  lebar kanvas, font, dan skala yang sama; tingginya mengikuti jumlah pesan.
- Angka 7 pt adalah `minimum_effective_pt` default di preset. Jika laporan
  menetapkan minimum lain, ubah nilai itu dan hitung ulang lebar kanvas;
  jangan mengubah font per diagram.

Aturan adaptif yang mengikat:

- **Font mengikuti rasio kanvas.** Jika lebar kanvas diperbesar, font dan
  geometri komponen harus diskalakan dengan rasio yang sama; jangan hanya
  memperbesar font atau hanya memperlebar kanvas.
- **Tinggi mengikuti isi.** Menambah baris/aksi/kelas/pesan menambah tinggi
  kanvas terlebih dahulu. Jika isi menuntut lebar baru, lebar baru berlaku
  untuk seluruh diagram jenis itu.
- **Lebar cetak per jenis.** Use case/activity/class/sequence semuanya 14 cm
  pada laporan ini; sequence tetap portrait dan tidak memakai halaman landscape.
  Jangan memaksa semua jenis memakai lebar yang sama jika aturan jenisnya
  berbeda.
- **Tidak ada target 11 pt paksa.** 11 pt adalah referensi desain lama, bukan
  syarat yang boleh menghasilkan pemecahan diagram otomatis. Yang wajib adalah
  rasio font/kanvas dan minimum efektif yang disepakati.
- Jika `pt efektif` di bawah minimum: ringkas isi atau perbesar kanvas/font
  secara bersama; jangan mengecilkan font, memakai landscape, atau mengubah
  satu sequence saja.
- Nilai `font_to_canvas_ratio`, `effective_pt_at_reference`,
  `minimum_effective_pt`, dan `recommended_print_width_cm` tersedia di blok
  `readability` setiap preset.

Preset tidak mengubah gambar yang sudah approved; ia hanya menjadi aturan
perhitungan untuk laporan berikutnya.

## Untuk laporan berikutnya

1. Salin seluruh folder `preset/` ke `<laporan-baru>/uml/preset/`.
   Salin `../design-uml.md` sebagai referensi desain; untuk metrik keluaran
   terbaru gunakan README preset dan `*_preset.json`.
2. Edit sumber sesuai jenis diagram:
   - use case: `diagram.json`;
   - activity: layout JSON di `layouts/`;
   - class: `class_diagram.json`;
   - sequence: `sequence_*.json`.
3. Jalankan generator; geometri dan tinggi konten dihitung mengikuti isi.
   Lebar kanvas mengikuti `canvas_policy.width_px` pada preset jenis tersebut.
4. Ekspor sesuai skala preset: use case 2×, activity sesuai layout, class 1×,
   sequence 1×. Masukkan ke laporan pada `print.width_cm`.
5. Caption ditulis di laporan, bukan di dalam gambar.
6. Periksa `readability.effective_pt_at_reference` dan
   `readability.recommended_print_width_cm` sebelum mengganti gambar di
   `gambar/`. Jangan memakai target 11 pt paksa; ikuti aturan adaptif.

### Aturan `actors`

```json
{
  "id": "op",
  "label": "Operator SKPD",
  "side": "left",
  "rows": [1, 4],
  "label_width": 100,
  "label_height": 60
}
```

- `id`: tanpa prefix; generator membuat `actor_op` dan `lbl_op`.
- `side`: `left` atau `right`.
- `rows`: baris use case yang dicakup aktor, 1-based. `[1, 4]` berarti baris 1 sampai 4;
  `[10, 10]` berarti hanya baris 10.
- `label_width` / `label_height`: ukuran kotak nama aktor. Label selalu
  **di-center tepat di bawah simbol aktor**; jarak vertikal memakai
  `actor.label_gap` (2 px). Tidak ada label yang diletakkan di samping figure.

### Aturan `use_cases`

```json
{
  "id": "login",
  "label": "Login",
  "actors": ["op", "admin", "kabid"]
}
```

- Urutan array = urutan baris dari atas ke bawah.
- `id`: tanpa prefix; generator membuat `uc_login` dan edge `e_<actor>_<id>`.
- `actors`: daftar ID aktor yang terhubung.
- Label maksimal 2 baris di dalam ellipse 340 × 82 pada font 22 px.
- Nama use case tidak boleh diubah maknanya; hanya pemenggalan/ringkasan yang disetujui.

## Geometri default

| Properti | Nilai |
|---|---|
| Kanvas | 900 × 1080 px (lebar tetap; tinggi otomatis mengikuti baris) |
| Container | x=270, y=20, 360 × 1042 (tanpa title) |
| Kolom ellipse | x=280, 340 × 82 |
| Baris pertama | y=40; jarak antar-baris 92 px |
| Gap aktor–container | kiri 140 px, kanan 145 px |
| Font | Helvetica 22 px |
| Efek cetak | ±9,7 pt pada lebar 14 cm |
| Label aktor | center di bawah simbol; `label_gap` 2 px |
| Arrow | garis lurus, `classic`, `endFill=1`, tanpa waypoint |

Aturan use case yang dikunci di `preset.json`:

- Satu kolom use case; container tanpa judul.
- Asosiasi aktor–use case selalu garis lurus tanpa waypoint.
- Label aktor selalu center di bawah stick figure, tidak di samping.
- Tidak ada label yang keluar shape/kanvas dan tidak ada edge yang menembus
  label aktor.
- Lebar kanvas sama untuk semua use case diagram; tinggi mengikuti jumlah baris.
- Jangan mengubah isi nama aktor/use case; hanya pemenggalan baris.

Semua nilai bisa diubah di `preset.json`; jangan ubah `preset.json` per laporan
kecuali memang ingin mengubah gaya global.

## Untuk diagram UML lain

Use case, activity, class, dan sequence sudah punya bagian sendiri di atas.
Untuk flowchart dan struktur organisasi yang belum memiliki preset khusus:

- Gunakan token warna, font, stroke, dan aturan arrow dari
  `activity_preset.json` atau `class_preset.json` sesuai kedekatan bentuk.
- Ikuti bagian 4 di `../design-uml.md`; jangan menganggap aturan sequence/class
  otomatis berlaku untuk flowchart.
- Simpan sumber `.drawio` di `<laporan>/uml/drawio/`.
- Sebelum dipakai sebagai preset baru, tentukan `canvas_policy` sendiri:
  lebar acuan, tinggi content-driven, dan konsistensi per jenis.
- Ekspor sesuai skala yang disetujui; jangan menambahkan judul di dalam gambar.

## Troubleshooting

- **Label keluar kanvas**: perkecil `label_width` atau geser `container.x`.
- **`--png` gagal**: pastikan `--drawio` menunjuk ke `draw.io.exe`, bukan folder.
- **Baris tidak sesuai**: `rows` memakai nomor 1-based dan tidak boleh melebihi jumlah use case.
- **Font terasa kecil di Word (activity/use case)**: pastikan gambar dimasukkan
  pada `print.width_cm`, bukan lebih kecil. Untuk class/sequence, ikuti bagian
  keterbacaan; jangan sekadar memperbesar font.
- **Ingin menambah use case**: tambahkan di `use_cases`; baris dan tinggi kanvas
  menyesuaikan selama `rows` masih valid.
