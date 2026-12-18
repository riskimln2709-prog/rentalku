# RENTALKU

Website rental mobil berbasis Django. Pelanggan bisa melihat armada dan memesan mobil, admin mengelola mobil dan pesanan lewat panel admin.

## Fitur
- Katalog mobil dan filter kategori
- Estimasi harga langsung, dengan atau tanpa sopir
- Registrasi, login, riwayat dan pembatalan pesanan
- Cek bentrok tanggal otomatis
- Dashboard admin dengan statistik dan grafik

## Teknologi
Python, Django, SQLite, Tailwind CSS (CDN), JavaScript

## Cara menjalankan
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata cars
python manage.py createsuperuser
python manage.py runserver
```

Situs: http://127.0.0.1:8000/  
Admin: http://127.0.0.1:8000/admin/