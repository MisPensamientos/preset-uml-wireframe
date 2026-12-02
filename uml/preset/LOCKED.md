# UML Preset — LOCKED

Status: **FROZEN**
Locked at: **2026-11-21** (Asia/Jakarta) — diperbarui setelah perubahan notasi flowchart
Scope: seluruh isi `laporan-pkl/uml/preset/` (preset, layout, template, generator,
dan README), kecuali `LOCKED.md` dan `LOCK.sha256`.

## Aturan

- Jangan mengubah, menghapus, atau meregenerasi file UML selama status ini aktif.
- Jangan menjalankan `generate_activity.py`, `generate_class.py`,
  `generate_sequence.py`, atau `generate_use_case.py` untuk mengubah output UML.
- Perubahan wireframe, laporan, atau DOCX tidak boleh menyentuh folder ini.
- Unlock hanya atas perintah eksplisit pengguna.

## Verifikasi

Dari folder `laporan-pkl/uml/preset`:

```bash
python - <<'PY'
import hashlib
bad = 0
for line in open('LOCK.sha256', encoding='utf-8'):
    digest, path = line.split('  ', 1)
    path = path.strip()
    if hashlib.sha256(open(path, 'rb').read()).hexdigest() != digest:
        print('FAILED', path)
        bad += 1
print('drift:', bad)
PY
```

Catatan: `sha256sum -c LOCK.sha256` tidak dipakai karena di shell Windows proyek ini
perintah tersebut melaporkan FAILED palsu meski isi file tidak berubah.

Jika ada baris `FAILED`, preset sudah berubah dan harus dikembalikan sebelum
pekerjaan lain dilanjutkan.

## Unlock

Jika pengguna meminta unlock:

1. Hapus atau arsipkan `LOCKED.md` dan `LOCK.sha256` setelah perubahan disetujui.
2. Jalankan ulang audit dan regenerasi UML yang terdampak.
3. Buat manifest baru hanya setelah persetujuan pengguna.
