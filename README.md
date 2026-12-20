# QuantLens

Aplikasi Streamlit untuk meneliti saham Bursa Efek Indonesia. Model lokal di Ollama memakai lima alat MCP untuk mengambil harga harian dari Yahoo Finance, menghitung kinerja, risiko dan indikator teknikal, serta membandingkan dua saham.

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

## Pengujian dan diagnosis

Jika Ollama melaporkan `CUDA error: shared object initialization failed`, QuantLens mencoba kembali satu kali dengan CPU untuk permintaan tersebut. Proses ini bisa memakan waktu lebih lama. Jika jawaban model gagal, hasil alat yang sudah selesai tetap tersedia di **Detail pengambilan data**.

Jalankan perintah berikut dari direktori proyek dalam lingkungan Python yang sudah diaktifkan.

| Perintah | Fungsi |
| --- | --- |
| `python -m pytest -q` | Menjalankan pengujian lokal tanpa koneksi pasar atau model aktif |
| `python -m ai.llm_client` | Memeriksa koneksi model Ollama |
| `python -m mcp_client.client` | Memeriksa daftar alat MCP dan permintaan harga BBCA ke Yahoo Finance |
| `python -m ai.assistant` | Menguji pertanyaan BBCA melalui model dan MCP |
