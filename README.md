# QuantLens

Aplikasi Streamlit untuk meneliti saham Bursa Efek Indonesia. Model lokal di Ollama memakai lima alat MCP untuk mengambil harga harian dari Yahoo Finance, menghitung kinerja, risiko dan indikator teknikal, serta membandingkan dua saham.

[Lihat demo](#demo-aplikasi) · [Jalankan aplikasi](#menjalankan-aplikasi) · [Lihat 17 kasus uji](#ringkasan-17-kasus-uji)

## Menjalankan aplikasi

Gunakan Python 3.11 dan Ollama. Dari direktori proyek di PowerShell, buat lingkungan Python dan pasang dependensi.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Di macOS atau Linux, gunakan `python3.11 -m venv .venv` dan `source .venv/bin/activate` sebelum perintah pip.

Buka Ollama atau jalankan `ollama serve` di terminal terpisah. Jalankan `ollama list` untuk melihat model yang tersedia. Jika model bawaan belum tersedia, unduh sekali dengan `ollama pull qwen3.5:9b-q4_K_M`.

Konfigurasi bawaan memakai `OLLAMA_HOST=http://localhost:11434` dan `OLLAMA_MODEL=qwen3.5:9b-q4_K_M`. Untuk menyesuaikannya, buat file `.env` berdasarkan [.env.example](.env.example). Pilih model yang mendukung pemanggilan alat. Mulai ulang Streamlit setelah mengubah konfigurasi.

```powershell
python -m streamlit run app.py
```

Buka alamat lokal yang ditampilkan Streamlit. Aplikasi membuka satu sesi MCP untuk setiap pertanyaan dan menutupnya setelah selesai. Akses internet diperlukan saat mengambil data pasar.

## Contoh riset

- Berapa harga terakhir BBCA?
- Bandingkan BBRI dan BMRI selama 6 bulan.
- Bagaimana kalau 3 bulan?

Gunakan kode empat huruf, dengan atau tanpa akhiran `.JK`. Periode yang tersedia adalah 1, 3, 6 bulan serta 1, 2, 5 tahun. Harga berasal dari kolom `Close` harian dengan `auto_adjust=False`. Tanggal mengikuti data yang tersedia dan dapat tertinggal dari waktu permintaan. Imbal hasil periode dihitung dari penutupan pertama hingga terakhir. Beberapa indikator membutuhkan lebih banyak hari perdagangan, misalnya SMA 50 memerlukan 50 harga penutupan.

Pilih **Detail pengambilan data** untuk memeriksa parameter dan hasil alat. **Riset baru** menghapus percakapan aktif. Model menerima sebagian riwayat terbaru (maksimal 2.400 karakter percakapan) beserta cakupan riset terakhir yang berhasil.

## Demo aplikasi

### Halaman utama

Ketik pertanyaan di kolom pencarian atau pilih salah satu contoh riset untuk memulai.

![Halaman utama QuantLens dengan contoh riset harga, kinerja, risiko, dan perbandingan saham](docs/screenshots/halaman-utama.png)

### Harga penutupan BBCA

Untuk melihat ringkasan perdagangan BBCA, minta harga pembukaan, harga tertinggi dan terendah, harga penutupan, serta volume transaksi. Tanggal di bawah harga penutupan menunjukkan hari perdagangan yang menjadi acuan jawaban.

![Harga penutupan BBCA dan tabel harga harian serta volume transaksi pada 18 Desember 2026](docs/screenshots/harga-bbca.png)

### Perbandingan BBCA dan BMRI

Gunakan `compare_stocks` untuk membandingkan kinerja BBCA dan BMRI selama enam bulan. Periksa tanggal awal dan akhir pada baris **Periode data** sebelum membandingkan imbal hasil, volatilitas tahunan, dan penurunan maksimum.

![Tabel perbandingan kinerja dan risiko BBCA dan BMRI selama enam bulan serta ringkasan imbal hasil](docs/screenshots/perbandingan-bbca-bmri.png)

### Detail pemanggilan alat MCP

Buka **Detail pengambilan data** pada hasil riset BBCA untuk melihat parameter dan respons `get_stock_price`. Cocokkan nilai `close` dan `date` dengan harga serta tanggal yang ditampilkan di atas jawaban. Jika panel ini tidak muncul, model belum mengambil data melalui MCP untuk jawaban tersebut.

![Detail pengambilan data yang menampilkan parameter BBCA dan respons alat MCP get_stock_price](docs/screenshots/detail-mcp.png)

## Pengujian dan diagnosis

### Ringkasan 17 kasus uji

`pytest` menjalankan 17 skenario dari 12 fungsi pengujian. Dua fungsi memakai `pytest.mark.parametrize` untuk menguji beberapa variasi input secara terpisah. Pengujian menggunakan data sintetis dan simulasi respons layanan sehingga bisa dijalankan tanpa akses internet atau model aktif.

| Modul | Jumlah | Skenario yang diuji |
| --- | ---: | --- |
| [Analitik dan indikator](tests/test_analytics.py) | 5 | Menghitung imbal hasil harian, imbal hasil periode, dan penurunan maksimum. Menolak tiga kondisi harga penutupan, yaitu seluruh nilai kosong, harga nol, atau nilai tak hingga. Memeriksa indikator yang tersedia saat riwayat hanya 20 hari. |
| [Asisten dan model](tests/test_assistant.py) | 4 | Mencoba ulang lewat CPU saat inisialisasi CUDA gagal, mempertahankan kode saham dan periode saat riwayat dipangkas, menyimpan hasil alat saat model gagal menjawab, serta membedakan kegagalan koneksi MCP dari kegagalan Ollama. |
| [Data pasar](tests/test_market_data.py) | 2 | Menormalkan kode saham seperti ` bbca.jk ` menjadi `BBCA.JK` dan menolak akhiran `.US`. Menangani respons kosong dari penyedia data. |
| [Server MCP](tests/test_mcp.py) | 6 | Memeriksa konsistensi tanggal dan harga pada lima alat. Menolak empat kondisi data harian, yaitu harga tertinggi di bawah penutupan, harga terendah nol, harga pembukaan kosong, dan volume negatif. Menolak perbandingan dua kode yang merujuk pada saham yang sama. |

Jalankan `python -m pytest -v` untuk melihat nama dan hasil setiap kasus uji.

### Diagnosis layanan

Jika Ollama melaporkan `CUDA error: shared object initialization failed`, QuantLens mencoba kembali satu kali dengan CPU untuk permintaan tersebut. Proses ini bisa memakan waktu lebih lama. Jika jawaban model gagal, hasil alat yang sudah selesai tetap tersedia di **Detail pengambilan data**.

Jalankan perintah berikut dari direktori proyek dalam lingkungan Python yang sudah diaktifkan.

| Perintah | Fungsi |
| --- | --- |
| `python -m pytest -q` | Menjalankan pengujian lokal tanpa koneksi pasar atau model aktif |
| `python -m ai.llm_client` | Memeriksa koneksi model Ollama |
| `python -m mcp_client.client` | Memeriksa daftar alat MCP dan permintaan harga BBCA ke Yahoo Finance |
| `python -m ai.assistant` | Menguji pertanyaan BBCA melalui model dan MCP |
