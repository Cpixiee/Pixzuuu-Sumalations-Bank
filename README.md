# 🏦 Pixzuuu Bank - Bank Digital Modern

Bank digital modern dengan interface yang keren dan fitur lengkap untuk generasi masa depan.

## ✨ Fitur Utama

- 🔐 **Sistem Login & Registrasi** - Autentikasi aman dengan hashing password
- 💳 **Kartu Digital Premium** - Kartu virtual dengan desain modern dan animasi
- 📊 **Dashboard Interaktif** - Lihat saldo, transaksi, dan statistik akun
- 🛒 **Pixzuuu Store** - Belanja produk premium dengan sistem pembayaran terintegrasi
- 💰 **Top-up Saldo** - Isi saldo dengan mudah dan cepat
- 📱 **Responsive Design** - Optimal di desktop dan mobile
- 🎨 **UI/UX Modern** - Design glassmorphism dengan animasi smooth

## 🚀 Cara Menjalankan

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Instalasi

1. **Clone atau download project ini**
```bash
cd ProjectSelf
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Jalankan aplikasi**
```bash
python app.py
```

4. **Buka browser dan akses**
```
http://localhost:5000
```

## 👤 Cara Menggunakan

### 1. Registrasi Akun Baru
- Klik "Daftar Sekarang" di halaman welcome
- Isi form registrasi (nama, username, email, password)
- Dapatkan bonus saldo awal Rp 100.000 dan kartu digital eksklusif!

### 2. Login ke Akun
- Masuk dengan username dan password yang sudah dibuat
- Akses dashboard untuk melihat semua fitur

### 3. Fitur Dashboard
- **Lihat Saldo**: Cek saldo terkini dengan animasi counting
- **Top-up Saldo**: Tambah saldo dengan mudah
- **Riwayat Transaksi**: Lihat 5 transaksi terakhir
- **Statistik Akun**: Info member sejak kapan dan total transaksi

### 4. Kartu Digital
- Klik "Kartu" di navbar untuk melihat kartu digital Anda
- Kartu dilengkapi dengan chip, nomor kartu, dan efek hover 3D
- Fitur keamanan tingkat tinggi dan informasi lengkap

### 5. Belanja di Pixzuuu Store
- Akses "Belanja" untuk melihat produk-produk premium
- Produk tersedia: iPhone, MacBook, AirPods, iPad, Apple Watch, Samsung Galaxy
- Beli langsung dengan saldo Pixzuuu Anda
- Dapatkan cashback 5% untuk setiap pembelian

## 🛠️ Teknologi yang Digunakan

- **Backend**: Flask (Python)
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3 (Glassmorphism), JavaScript
- **Icons**: Font Awesome 6
- **Fonts**: Inter (Google Fonts)
- **Security**: Werkzeug password hashing
- **Images**: Unsplash API

## 📁 Struktur Project

```
ProjectSelf/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Dokumentasi project
├── pixzuuu_bank.db       # SQLite database (auto-generated)
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── welcome.html      # Landing page
│   ├── login.html        # Login form
│   ├── register.html     # Registration form
│   ├── dashboard.html    # User dashboard
│   ├── card.html         # Digital card view
│   └── shop.html         # Shopping page
└── static/              # Static files
    ├── css/
    │   └── style.css     # Main stylesheet
    ├── js/
    │   └── main.js       # JavaScript functionality
    └── images/          # Image assets
```

## 🎨 Design Highlights

- **Glassmorphism UI**: Background blur dengan transparansi
- **Gradient Colors**: Purple-blue gradient yang elegan
- **Smooth Animations**: Hover effects dan transitions
- **3D Card Effect**: Kartu digital dengan efek 3D
- **Responsive Grid**: Layout yang adaptif di semua device
- **Modern Typography**: Font Inter untuk readability optimal

## 🔒 Keamanan

- Password di-hash menggunakan Werkzeug
- Session management untuk autentikasi
- Input validation untuk mencegah injection
- CSRF protection dengan secret key

## 💡 Fitur Bonus

- **Cashback System**: 5% untuk setiap pembelian
- **Premium Membership**: Status eksklusif dengan benefit
- **Real-time Balance**: Update saldo secara real-time
- **Transaction History**: Riwayat lengkap semua transaksi
- **Mobile Optimized**: Perfect di smartphone dan tablet

## 🚀 Pengembangan Selanjutnya

Fitur yang dapat ditambahkan:
- Transfer antar user
- QR Code payment
- Notifikasi push
- Multi-currency support
- Investment features
- Loan calculator

---

**Pixzuuu Bank** - Bank Digital Modern untuk Generasi Masa Depan 🌟

Dibuat dengan ❤️ menggunakan Flask dan teknologi web modern.
