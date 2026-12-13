STOCKIFY V2 - Django 5.2 LTS / SQLite

UPGRADE DARI V1 (disarankan):
1. Hentikan server (Ctrl+C). Salin seluruh D:\Stockify ke folder backup.
2. Ekstrak ZIP ke folder baru D:\StockifyV2 (pastikan manage.py ada di folder kerja).
3. Salin db.sqlite3, folder media, dan semua file migration .py dari inventory\migrations versi lama ke folder baru. Jangan hapus database atau migration lama. Jangan menyalin .venv lama.
4. Buka folder baru di VS Code. Jalankan perintah di bawah, lewati seed_demo dan createsuperuser jika data/akun lama sudah ada.

INSTALASI BARU (PowerShell):
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py makemigrations inventory
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py setup_roles --demo
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test inventory
.\.venv\Scripts\python.exe manage.py runserver

Buka http://127.0.0.1:8000/.
Admin: akun superuser sendiri. Petugas: petugas. Manajer: manajer. Password dimasukkan sendiri saat setup_roles --demo. Jangan mengetik perintah berikutnya ketika prompt password masih terbuka.
Superuser mengelola akun/grup pada /admin/auth/user/. Gunakan tepat satu grup per akun. Akun non-superuser tidak perlu staff.

Alur: admin/petugas mencatat barang masuk (stok bertambah), mengajukan keluar (stok belum berubah), manajer menyetujui (stok berkurang jika cukup) atau menolak. Opname mencatat stok aktual dan selisih. Riwayat mencatat pengguna, waktu, status dan perubahan. Barang baru dimulai dari nol, isi stok lewat barang masuk. Laporan PDF persediaan, Excel persediaan dan transaksi. Grafik total masuk/keluar berdasarkan transaksi yang disetujui sejak V2; stok lama tidak dibuat menjadi transaksi fiktif.

Batasan: Chat AI, QR Code, dark mode dan notifikasi aktif belum disertakan. Status stok rendah tampil di dashboard. Server lokal, bukan konfigurasi produksi. Sintaks Python diperiksa; pengujian Django belum dijalankan di lingkungan pembuat ZIP karena paket tidak tersedia. Jalankan test di laptop sebelum menyatakan final.
