# 🕷️ Polite Web Scraping & Data Extraction Toolkit

[![CI](https://github.com/dawooodd/scraping/actions/workflows/ci.yml/badge.svg)](https://github.com/dawooodd/scraping/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Code Style: Ruff](https://img.shields.io/badge/code%20style-ruff-D7FF64)](https://docs.astral.sh/ruff/)

## 💡 Apa Fungsi Proyek Ini? (Bahasa Mudah untuk Orang Awam)

Saat butuh mengumpulkan ratusan harga produk atau tabel data dari situs web secara rutin, menyalin satu per satu sangat lambat dan rawan salah ketik.

**Polite Web Scraping Toolkit** adalah alat Python modular untuk **mengambil data web secara otomatis, sopan, dan langsung bersih siap analisis**:
- **Sopan ke Server:** Memeriksa izin `robots.txt`, memberi jeda antar permintaan (*rate limiting*), dan otomatis mencoba ulang jika koneksi sempat terputus (*exponential backoff*).
- **Pembersih Otomatis:** Membuang data ganda & produk tidak valid, mengekstrak angka rating dari teks acak, serta menyamakan harga Rupiah dan Dolar (USD → IDR).
- **Siap Dipakai Langsung:** Menghasilkan arsip **CSV**, **JSON**, dan catatan audit (`run_manifest.json`) lengkap dengan pengujian otomatis (`pytest`).

---

## 🏗️ Alur Kerja Pipeline

```text
Halaman Web / HTML  ──►  PoliteHttpClient (robots.txt + jeda + retry)
                    ──►  Parsers (kartu produk & tabel HTML via BeautifulSoup4)
                    ──►  Cleaner (buang duplikat, normalisasi harga IDR & rating)
                    ──►  Output: products_clean.csv + products_clean.json + run_manifest.json
```

---

## 🚀 Cara Menjalankan (Coba Mode Demo Offline 10 Detik)

```bash
git clone https://github.com/dawooodd/scraping.git
cd scraping
pip install -e ".[dev]"

# Jalankan demo offline menggunakan katalog contoh
python cli.py --demo

# Jalankan seluruh pengujian otomatis & linter
ruff check .
pytest -q
```

### Contoh Scraping URL Langsung
```bash
python cli.py --url https://contoh-situs-publik.test/katalog --out output
```

---

## 📂 Struktur Proyek

```text
scraping/
├── src/scraping_toolkit/
│   ├── client.py       # HTTP client sopan (robots.txt, rate-limit, retry backoff)
│   ├── parsers.py      # Parser kartu produk, tabel HTML, harga IDR & rating
│   └── pipeline.py     # Orkestrator ekstrak -> bersih -> ekspor + manifest audit
├── examples/
│   └── sample_catalog.html
├── tests/
│   └── test_toolkit.py # Pengujian unit offline otomatis (pytest)
├── cli.py
└── .github/workflows/ci.yml
```

Dikembangkan oleh **Muchammad Nasich** (`github.com/dawooodd`).
