# Sistem Rekomendasi Platform Donasi Digital (Studi Kasus: Masyarakat Madura)

Aplikasi web interaktif berbasis **Streamlit** untuk penelitian skripsi berjudul:
> **"Sistem Rekomendasi Platform Donasi Digital Menggunakan Metode Hybrid Content-Based Filtering dan Collaborative Filtering (Studi Kasus: Masyarakat Madura)"**  
> Program Studi S1 Sistem Informasi — Jurusan Teknik Informatika — Fakultas Teknik  
> **Universitas Trunodjoyo Madura (2026)**

---

## Deskripsi Proyek

Aplikasi ini mengimplementasikan sistem rekomendasi **Hybrid** yang menggabungkan **Content-Based Filtering (CBF)** dan **User-Based Collaborative Filtering (UBCF)** menggunakan mekanisme **Dynamic Weighting** untuk merekomendasikan **Top-3 platform donasi digital** yang paling sesuai dengan preferensi dan pengalaman pengguna di Pulau Madura (Bangkalan, Sampang, Pamekasan, dan Sumenep).

### 7 Platform Kandidat
1. **KitaBisa** (*Crowdfunding*)
2. **AyoBantu** (*Crowdfunding*)
3. **BenihBaik** (*Crowdfunding*)
4. **BAZNAS** (*Lembaga Zakat*)
5. **Lazismu** (*Lembaga Zakat*)
6. **Dompet Dhuafa** (*Lembaga Zakat*)
7. **LMI** (*Lembaga Zakat*)

---

## Metodologi yang Diimplementasikan

1. **Dataset & Preprocessing**
   - Data survei awal: **352 responden** → setelah *data cleaning*: **306 responden valid** dengan **595 rating** (tingkat *sparsity* **72,22%**).
   - Pembagian data menggunakan skema **Leave-One-Out (LOO)**: **187 pengguna uji** (1 rating relevan $\ge 4$ disembunyikan per pengguna uji) dan **119 pengguna khusus data latih**.
2. **Content-Based Filtering (CBF)**
   - Profil preferensi pengguna dibentuk dari rata-rata **19 pernyataan** pada **5 konstruk**: *Performance Expectancy* (`PE`), *Effort Expectancy* (`EE`), *Social Influence* (`SI`), *Facilitating Conditions* (`FC`), dan *Trust* (`TR`).
   - Profil representatif 7 platform dihitung sebagai **rata-rata berbobot rating** pada data latih.
   - Kecocokan pengguna terhadap platform kandidat dihitung menggunakan **Cosine Similarity** dengan *masking* pada platform yang sudah dinilai.
3. **User-Based Collaborative Filtering (UBCF)**
   - Kemiripan antar pengguna dihitung menggunakan **Cosine Similarity** pada matriks *user-item* data latih dengan syarat minimal **$|I_{uv}| \ge 2$** platform bersama.
   - Prediksi rating menggunakan **k-Nearest Neighbors ($k = 3$)**, dilengkapi mekanisme **fallback** ke rata-rata rating platform pada data latih apabila tidak ditemukan tetangga yang memenuhi syarat.
4. **Normalisasi Min-Max & Dynamic Weighting**
   - Skor CBF dan UBCF dinormalisasi ke rentang `0,0–1,0` secara terpisah per pengguna khusus untuk platform kandidat baru (*masking* item latih).
   - Penggabungan skor: $\text{Score}_{\text{hybrid}} = \alpha_u \cdot \text{CBF}_{\text{norm}} + \beta_u \cdot \text{UBCF}_{\text{norm}}$ dengan aturan bobot dinamis berdasarkan jumlah rating data latih ($n_u$):
     - $n_u = 0$: $\alpha = 1{,}00, \; \beta = 0{,}00$ (*cold-start* penuh)
     - $n_u = 1$: $\alpha = 0{,}70, \; \beta = 0{,}30$ (dominan CBF)
     - $n_u = 2$: $\alpha = 0{,}50, \; \beta = 0{,}50$ (seimbang)
     - $n_u \ge 3$: $\alpha = 0{,}30, \; \beta = 0{,}70$ (dominan UBCF)
5. **Evaluasi 3 Skenario (Leave-One-Out)**
   - **Skenario 1 (CBF):** Hit Top-3 = 121/187 (64,71%) | Precision@3 = `0,2157` | NDCG@3 = `0,4333`
   - **Skenario 2 (UBCF):** Hit Top-3 = 115/187 (61,50%) | Precision@3 = `0,2050` | NDCG@3 = `0,4253`
   - **Skenario 3 (Dynamic-Weight Hybrid):** Hit Top-3 = 119/187 (63,64%) | Precision@3 = `0,2121` | **NDCG@3 = `0,4406`**

---

## Fitur Aplikasi (4 Menu Utama)

1. **Dataset & Preprocessing:** Menampilkan data mentah survei, hasil *cleaning*, grafik distribusi rating & 5 konstruk, matriks rating *user-item*, serta pembagian Data Latih & Uji (*Leave-One-Out*).
2. **Proses Pemodelan:** Menampilkan profil 7 platform CBF, statistik & matriks kemiripan UBCF, prediksi k-NN ($k=3$), normalisasi Min-Max, serta distribusi *Dynamic Weighting*.
3. **Sistem Rekomendasi:**
   - **Pengguna Baru (Di Luar Dataset):** Formulir identitas opsional, 19 pernyataan konstruk (PE–TR), pilihan opsional 0–6 platform beserta rating (mendukung *cold-start* $n_u=0$ hingga $n_u \ge 1$), kartu rekomendasi Top-3, tabel rincian skor, serta manajemen riwayat (unduh & hapus).
   - **Uji Responden Dataset (R1–R306):** Inspeksi profil, riwayat rating latih, perbandingan Top-3 (CBF vs UBCF vs Hybrid), dan kecocokan dengan data uji.
4. **Evaluasi Model:** Perbandingan metrik **Precision@3** dan **NDCG@3** antar 3 skenario lengkap dengan grafik batang dan rincian hasil per pengguna uji.

---

## Struktur File

```text
├── .streamlit/
│   └── config.toml          # Konfigurasi tema terang (biru & putih)
├── app.py                   # Aplikasi utama Streamlit
├── requirements.txt         # Daftar dependensi Python
├── Dataset.xlsx             # Dataset mentah hasil survei
├── Hasil_Cleaning.xlsx      # Dataset valid hasil cleaning (306 responden)
├── Matriks_Rating.xlsx      # Matriks rating user-item
├── Data_Latih_Uji.xlsx      # Hasil split Leave-One-Out (Data Latih & Data Uji)
├── Logo Utm.png             # Logo UTM (favicon tab browser)
├── LOGO LOGO.png            # Logo institusi pada header halaman
└── README.md                # Dokumentasi proyek
```

---

## Cara Menjalankan Secara Lokal

```bash
# 1. Clone repository
git clone https://github.com/VIKASIRMANWANSYAH/Streamlit_Platform.git
cd Streamlit_Platform

# 2. Buat virtual environment & install dependensi
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt

# 3. Jalankan aplikasi Streamlit
streamlit run app.py
```

Aplikasi akan terbuka pada `http://localhost:8501`.
