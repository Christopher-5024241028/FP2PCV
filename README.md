# Proyek 2 — Pengukuran Subjek dan Objek Menggunakan Stereo Camera

**Mata Kuliah:** Pengolahan Citra dan Video (Proyek 2 & EAS)  
**Nama:** Christopher _[lengkapi nama belakang]_  
**NRP:** `5024241028`  
**Bentuk Pengerjaan:** Individu  

> Program untuk mengukur ukuran sebenarnya dari **subjek (tinggi badan orang)** dan **objek yang dipegang (panjang, lebar, dan tinggi)** dalam satuan sentimeter (`cm`) menggunakan **video stereo camera** yang dikalibrasi sendiri dengan papan chessboard. Seluruh implementasi hanya menggunakan **OpenCV** dan **NumPy**.

---

## Tautan Video & Dokumentasi (Google Drive)

Karena batas ukuran file GitHub (100 MB), video rekaman asli dan video hasil pemrosesan disimpan di Google Drive:

- **Folder Google Drive (semua bukti & video):** [Buka Folder FP2 PCV](https://drive.google.com/drive/folders/1VoOcpu-napiYWojqIK6O3AjmFf7dYcDx?usp=sharing)
- **Video rekaman asli (`FIX INI_213718_fixed.avi`):** [Tonton / Unduh Video Asli](https://drive.google.com/file/d/1EnMyzoSh6viWKX3Dmy9XJ4I3G5TIELM3/view?usp=sharing)
- **Video hasil program (`depan_output.mp4`):** [Tonton / Unduh Video Hasil](https://drive.google.com/file/d/1sVbUjVb9Pgdd1BXE6zHjFHFdD475so7x/view?usp=sharing)

---

## 1. Alat dan Bahan

| Komponen | Spesifikasi / Keterangan |
|---|---|
| **Stereo Camera** | Dual USB Webcam lab pada bracket tripod (`CAMERA_MODE = "dual"`), resolusi per kamera **`640 × 480`** (rekaman side-by-side `1280 × 480`), jarak antar-lensa hasil ukur manual **`10.0 cm`** (`100 mm`) |
| **Papan Kalibrasi** | Chessboard **`9 × 6` inner corners** (`10 × 7` kotak), ukuran sisi kotak **`25.0 mm`**, dicetak skala 100% dan ditempel pada papan rata |
| **Subjek (Orang)** | Tinggi badan asli **`177.0 cm`** (tanpa alas kaki, sesuai kondisi saat perekaman) |
| **Objek yang Dipegang** | Kaleng biskuit Khong Guan (dominan merah–oranye), ukuran asli **`16.0 cm` (panjang) × `13.0 cm` (lebar/tebal) × `23.5 cm` (tinggi)** |
| **Software** | Python `3.14.7`, OpenCV (`opencv-python`), NumPy (`numpy`) |

---

## 2. Dasar Teori Singkat

1. **Model Kamera Pinhole & Kalibrasi Kamera:**  
   Proyeksi titik 3D $(X, Y, Z)$ ke bidang citra $(u, v)$ dimodelkan oleh matriks intrinsik $K$ (focal length $f_x, f_y$ dan principal point $c_x, c_y$) serta koefisien distorsi lensa $(k_1, k_2, p_1, p_2, k_3)$. Dengan memotret pola chessboard yang jarak antar sudutnya diketahui dari banyak pose, `cv2.calibrateCamera` mengestimasi $K_1, D_1, K_2, D_2$, lalu `cv2.stereoCalibrate` mengestimasi rotasi relatif $R$ dan translasi $T$ antar kedua kamera (dengan baseline $B = \|T\|$).

2. **Stereo Rectification:**  
   Menggunakan `cv2.stereoRectify` dan `cv2.remap`, kedua gambar diproyeksikan ke bidang citra yang sejajar secara epipolar sehingga garis epipolar menjadi horizontal. Akibatnya, titik objek yang sama di dunia nyata berada pada **baris piksel yang sama** ($y_{\text{kiri}} \approx y_{\text{kanan}}$) di kedua gambar.

3. **Disparity dan Kedalaman ($Z$):**  
   Pergeseran horizontal $d = x_{\text{kiri}} - x_{\text{kanan}}$ dihitung menggunakan algoritma **Semi-Global Block Matching** (`cv2.StereoSGBM_create`). Kedalaman objek dari kamera diperoleh melalui triangulasi:

   $$Z = \frac{f \cdot B}{d}$$

   dengan $f$ adalah focal length setelah rectification (piksel), $B$ baseline kamera (mm), dan $d$ disparity (piksel).

4. **Konversi Ukuran Piksel ke Sentimeter:**  
   Benda dengan panjang/tinggi $h_{\text{px}}$ piksel pada jarak $Z$ dari kamera memiliki ukuran fisik sebenarnya:

   $$H_{\text{asli}} = \frac{h_{\text{px}} \cdot Z}{f}$$

---

## 3. Metode dan Arsitektur Program

### Alur Pipeline

```text
25 Pasang Foto Chessboard ─► calibrateCamera (K1,D1,K2,D2) ─► stereoCalibrate (R,T) ─► stereoRectify (R1,R2,P1,P2,Q)
                                                                                                   │
Video Stereo (KIRI|KANAN) ─► Rectification tiap frame ─► Disparity (StereoSGBM) ─► Kedalaman Z ────┤
                                                                                                   ▼
   Segmentasi Orang (MOG2 + filter kedalaman) & Objek (HSV + minAreaRect) ─► Ukuran (cm) ─► Median lintas frame
```

### Penjelasan Tiap Tahap Pengukuran
- **Segmentasi Subjek (Orang):** 30 frame awal video berisi ruangan kosong untuk melatih model background **MOG2** (`cv2.createBackgroundSubtractorMOG2`, dengan pembuangan bayangan). Mask foreground disaring lagi menggunakan rentang kedalaman valid (`50 – 450 cm`) dan operasi morfologi (`medianBlur`, `MORPH_OPEN`, `MORPH_CLOSE`), lalu diambil kontur terbesar. Jarak badan $Z_{\text{badan}}$ diambil dari **median** nilai $Z$ pada area torso (`15% – 55%` tinggi kontur, mengecualikan area objek yang dipegang) agar tahan terhadap noise lantai/kaki. Tinggi badan dihitung dari selisih baris paling atas (kepala) dan paling bawah (kaki): $H = (y_{\text{kaki}} - y_{\text{kepala}} + 1) \cdot Z_{\text{badan}} / f$.
- **Segmentasi Objek (Kaleng):** Menggunakan threshold warna **HSV wrap-around** khusus warna merah–oranye (`H: 165–179` dan `0–24`, `S: 119–255`, `V: 80–255`) yang dibatasi di sekitar bounding box subjek. Kontur terbesar dipasang bounding box minimum berotasi (`cv2.minAreaRect`). Jarak objek $Z_{\text{objek}}$ diambil dari median kedalaman di bagian dalam mask objek (hasil erosi agar tidak tercampur kedalaman badan).
- **Pengukuran 3 Dimensi Objek:** Pada video yang sama, subjek memegang kaleng menghadap depan pada segmen `14.5 – 16.8 s` untuk mengukur **panjang & tinggi**, lalu memutar kaleng `90°` pada segmen `22.0 – 23.7 s` untuk mengukur **lebar/tebal**.
- **Stabilisasi:** Hasil akhir pada setiap segmen diambil sebagai **median** dari seluruh frame valid dalam rentang waktu tersebut.

### Struktur File Proyek

| File | Fungsi |
|---|---|
| `main.py` | Entry point tunggal (menu interaktif & mode `--demo` satu perintah) |
| `config.py` | Konfigurasi terpusat (kamera dual, chessboard, ground truth, rentang waktu demo) |
| `stereo_utils.py` | Utilitas kamera stereo, video, rectification, StereoSGBM, HSV, dan anotasi |
| `00_generate_chessboard.py` | Generator pola chessboard A4 siap cetak |
| `01_test_camera.py` | Scan index kamera & pengecekan orientasi kiri/kanan |
| `02_capture_chessboard.py` | Pengambilan pasangan foto chessboard kiri & kanan secara bersamaan |
| `03_calibrate.py` | Kalibrasi intrinsik tiap kamera, kalibrasi stereo, dan parameter rectification |
| `04_record_video.py` | Perekaman video stereo side-by-side (`.avi`) |
| `05_rectify_check.py` | Pengujian dan visualisasi garis epipolar sebelum vs sesudah rectification |
| `06_tune_disparity.py` | Tuning parameter StereoSGBM interaktif + cek jarak klik titik |
| `07_hsv_picker.py` | Penentuan rentang warna HSV objek secara interaktif |
| `08_measure.py` | **Program utama:** memproses video stereo → ukur tinggi orang & objek (cm) + video output |
| `09_evaluate.py` | Perbandingan otomatis hasil program vs ukuran asli (`results/evaluation.md`) |
| `swap_video_lr.py` | Utilitas menukar sisi kiri↔kanan pada rekaman video side-by-side |

---

## 4. Hasil Kalibrasi Stereo

Kalibrasi dilakukan menggunakan **25 pasang foto chessboard** (`9 × 6` inner corner, kotak `25.0 mm`) pada resolusi **`640 × 480`** per kamera. Seluruh 25 pasang berhasil terdeteksi dengan error per foto berkisar antara **`0.103 – 0.350 px`**.

| Parameter | Nilai |
|---|---|
| Jumlah pasangan foto valid | 25 dari 25 pasang |
| Resolusi tiap kamera | `640 × 480` piksel |
| RMS reprojection error kamera kiri | **`0.2226 px`** |
| RMS reprojection error kamera kanan | **`0.2365 px`** |
| **RMS stereo calibration** | **`0.3230 px`** (< 0.5 px — sangat baik) |
| **Baseline $\|T\|$ (hasil kalibrasi)** | **`106.58 mm`** (`10.66 cm`) |
| **Baseline (diukur manual penggaris)** | **`100.0 mm`** (`10.0 cm`) |
| Focal length setelah rectification (`alpha = -1`) | **`508.62 px`** |
| Field of View (Horizontal / Vertikal) | `64.1° / 50.4°` |

<details>
<summary><b>Lihat Matriks Lengkap Kalibrasi (K1, D1, K2, D2, R, T)</b></summary>

```text
K kiri (camera matrix):
[[511.3535   0.     312.8648]
 [  0.     510.0464 235.846 ]
 [  0.       0.       1.    ]]
Distorsi kiri  (k1 k2 p1 p2 k3): [ 0.0504  0.1146 -0.0006 -0.0062 -0.3494]

K kanan (camera matrix):
[[508.3403   0.     313.9647]
 [  0.     507.1844 234.9307]
 [  0.       0.       1.    ]]
Distorsi kanan (k1 k2 p1 p2 k3): [ 0.0439  0.1768 -0.001  -0.0049 -0.4953]

R (rotasi kamera kanan relatif kiri):
[[ 0.9894  0.0045  0.1453]
 [ 0.002   0.999  -0.0444]
 [-0.1454  0.0443  0.9884]]

T (translasi, mm): [-106.0132, -1.2263, 10.9504]
```

</details>

Kedua matriks intrinsik $K_{\text{kiri}}$ dan $K_{\text{kanan}}$ menunjukkan focal length yang konsisten (`~508–511 px`) dengan titik pusat dekat tengah citra (`~313, 235`), serta baseline hasil kalibrasi (`106.58 mm`) sesuai dengan pengukuran fisik antar lensa (`~100 mm`).

---

## 5. Hasil Rectification

Pengujian rectification dilakukan dengan mendeteksi ulang seluruh sudut chessboard pada 25 pasang gambar (**1.350 titik**) dan menghitung selisih baris vertikal $|y_{\text{kiri}} - y_{\text{kanan}}|$ sebelum dan sesudah rectification:

| Kondisi | Rata-rata $\|y_{\text{kiri}} - y_{\text{kanan}}\|$ | Maksimum $\|y_{\text{kiri}} - y_{\text{kanan}}\|$ |
|---|---:|---:|
| **Sebelum rectification** | `24.804 px` | `41.784 px` |
| **Sesudah rectification** | **`0.244 px`** | **`1.411 px`** |

Error epipolar vertikal turun sebesar **99.0%** hingga mencapai presisi sub-piksel (`0.244 px < 1.0 px`).

**Sebelum Rectification (titik korespondensi tidak sejajar baris):**
![Sebelum Rectification](results/rectify_before.png)

**Sesudah Rectification (titik yang sama tepat berada pada baris horizontal hijau yang sama):**
![Sesudah Rectification](results/rectify_after.png)

**Bukti Rectification pada Frame Video:**  
Garis horizontal hijau tepat memotong fitur yang sama (kacamata, bahu, kaki, tepi monitor TV, dan lemari) pada baris yang sama di citra kiri dan kanan:
![Rectification Frame Video](results/rectify_video_frame.png)

---

## 6. Disparity Map dan Estimasi Jarak

Disparity dihitung dengan `cv2.StereoSGBM_create` pada resolusi penuh (`640 × 480`). Warna hangat (kuning–hijau) menunjukkan objek lebih dekat (jaket di meja kiri & lemari di kanan), biru muda menunjukkan subjek yang berdiri di tengah ruangan, dan biru tua menunjukkan dinding latar belakang.

![Disparity Map dan Cek Jarak](results/disparity_side_by_side.png)

Pada pengujian klik langsung maupun pengukuran video, jarak subjek terbaca stabil di **`249.2 cm`** dan jarak kaleng yang dipegang di depan dada terbaca **`225.3 cm`** — selisih **`~24 cm`** lebih dekat ke kamera dibanding badan, sesuai posisi lengan saat memegang objek di depan dada.

---

## 7. Hasil Pengukuran dari Video

Input program berupa video rekaman `FIX INI_213718_fixed.avi` (`713 frame`, `30.0 fps`, durasi `~23.8 detik`).

### Segmen Depan (`t = 14.5 – 16.8 s`) — Tinggi Badan, Panjang & Tinggi Objek
![Hasil Pengukuran Depan](results/depan_snapshot.png)

### Segmen Samping (`t = 22.0 – 23.7 s`) — Lebar/Tebal Objek (Diputar 90°)
![Hasil Pengukuran Samping](results/samping_snapshot.png)

---

## 8. Evaluasi dan Analisis

Berikut perbandingan hasil pengukuran program (median pada segmen stabil) terhadap ukuran asli yang diukur secara manual menggunakan meteran:

| Besaran | Segmen Video | Ukuran Asli (cm) | Hasil Program (cm) | Std (cm) | Error (cm) | Error (%) |
|---|---|---:|---:|---:|---:|---:|
| **Tinggi badan** | `depan` (`14.5–16.8 s`) | 177.0 | **170.0** | 2.27 | -7.0 | **3.9%** |
| **Jarak orang ke kamera** | `depan` (`14.5–16.8 s`) | 207.0 | **249.2** | 2.98 | +42.2 | **20.4%** |
| **Panjang objek** (horizontal) | `depan` (`14.5–16.8 s`) | 16.0 | **15.5** | 1.30 | -0.5 | **2.9%** |
| **Tinggi objek** (vertikal) | `depan` (`14.5–16.8 s`) | 23.5 | **21.4** | 1.99 | -2.1 | **8.8%** |
| **Lebar/tebal objek** (diputar 90°) | `samping` (`22.0–23.7 s`) | 13.0 | **14.0** | 0.19 | +1.0 | **7.4%** |

- **Rata-rata error absolut (seluruh 5 besaran):** **`8.69%`**
- **Rata-rata error absolut dimensi subjek & objek (4 besaran utama):** **`5.75%`**

### Analisis Sumber Error

1. **Pengukuran Tinggi Badan (`170.0 cm` vs `177.0 cm`, error `3.9%`):**  
   Hasil sudah cukup akurat dengan selisih `-7.0 cm`. Pada resolusi `640 × 480` dan jarak `~2.5 m`, 1 piksel mewakili `~0.49 cm` ($\approx 250 / 508.6$). Selisih sekitar ~14 piksel terutama berasal dari bagian puncak rambut gelap dan tepi telapak kaki pada lantai terang yang sedikit tereduksi oleh proses segmentasi MOG2 dan operasi morfologi, serta sedikit kemiringan sudut pandang kamera terhadap sumbu vertikal tubuh.
2. **Pengukuran Dimensi Objek (`15.5 × 14.0 × 21.4 cm` vs `16.0 × 13.0 × 23.5 cm`, error `2.9% – 8.8%`):**  
   Dimensi panjang (`2.9%`) dan lebar/tebal saat diputar 90° (`7.4%`, std hanya `0.19 cm`) sangat akurat. Pada tinggi objek (`-2.1 cm` / `8.8%`), bagian bawah kemasan kaleng memiliki motif krem terang serta sebagian tepinya tertutup jari saat dipegang, sehingga mask HSV sedikit lebih pendek dibanding tinggi fisik kaleng sebenarnya.
3. **Selisih Jarak Orang (`249.2 cm` vs catatan awal `207.0 cm`, error `20.4%`):**  
   Penandaan jarak manual `207 cm` dilakukan pada percobaan awal; saat perekaman video final (`FIX INI_213718`), subjek sempat mundur sekitar `35–40 cm` agar seluruh tubuh dari ujung kepala hingga telapak kaki masuk penuh ke dalam frame (`FOV` vertikal `50.4°`). Hal ini terkonfirmasi secara geometris oleh tinggi piksel subjek (~347 px pada $f = 508.62$ px yang sesuai dengan jarak ~2.5 m) dan konsistensi selisih jarak antara tubuh (`249.2 cm`) dengan objek di depan dada (`225.3 cm`).
4. **Sensitivitas Kedalaman Stereo terhadap Jarak:**  
   Secara teoritis, ketidakpastian kedalaman stereo mengikuti $\Delta Z \approx \frac{Z^2}{f \cdot B}\Delta d$. Pada jarak $Z \approx 2.5\text{ m}$ dengan $f = 508.62\text{ px}$ dan $B = 106.58\text{ mm}$, kesalahan disparity sebesar `0.5 px` saja menghasilkan pergeseran kedalaman $\Delta Z \approx 5.8\text{ cm}$.
5. **Lingkungan Lab & Dual Webcam Terpisah:**  
   Latar belakang ruangan lab yang tidak sepenuhnya statis (adanya aktivitas di belakang subjek) serta potensi jeda capture milidetik antar dua webcam USB terpisah dapat menimbulkan noise kontur/disparity pada frame tertentu. Agregasi **median lintas frame** pada segmen diam efektif meredam outlier sehingga standar deviasi tetap rendah (`0.19 – 2.98 cm`).

---

## 9. Kesimpulan

Program pengukuran ukuran sebenarnya dari subjek dan objek menggunakan stereo camera berhasil dibangun murni menggunakan **OpenCV** dan **NumPy** dengan input berupa **video**:
1. **Kalibrasi stereo** pada 25 pasang chessboard menghasilkan **RMS stereo `0.3230 px`** dan baseline **`106.58 mm`**.
2. **Rectification** menurunkan rata-rata error epipolar vertikal dari **`24.804 px` → `0.244 px`** (penurunan `99.0%`), terbukti sejajar baik pada chessboard maupun frame video.
3. **Disparity (StereoSGBM) dan triangulasi** menghasilkan peta kedalaman yang jelas dan jarak konsisten antara tubuh (`249.2 cm`) serta objek di depan dada (`225.3 cm`).
4. **Pengukuran dimensi** mencapai akurasi sangat baik dengan rata-rata error dimensi sebesar **`5.75%`** (tinggi badan `3.9%`, panjang objek `2.9%`, tinggi objek `8.8%`, dan lebar objek `7.4%`), serta rata-rata error keseluruhan **`8.69%`**.

---

## 10. Cara Menjalankan Program

### Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### Menjalankan Demo Lengkap (Satu Perintah)
Pastikan video stereo (`FIX INI_213718_fixed.avi`) berada di folder `videos/`, lalu jalankan:
```bash
python main.py --demo
```
Perintah ini otomatis menjalankan: **ringkasan kalibrasi → cek & preview rectification → pengukuran video secara live + disparity map (`depan` & `samping`) → tabel evaluasi**.  
*(Untuk menjalankan ulang proses kalibrasi dari awal saat demo, tambahkan `--recalibrate`.)*

### Menu Interaktif (Semua Tahap `0–9`)
```bash
python main.py
```

### Menjalankan Tahap Secara Terpisah
```bash
python 03_calibrate.py
python 05_rectify_check.py --video "videos/FIX INI_213718_fixed.avi"
python 06_tune_disparity.py --video "videos/FIX INI_213718_fixed.avi"
python 07_hsv_picker.py --video "videos/FIX INI_213718_fixed.avi"
python 08_measure.py --video "videos/FIX INI_213718_fixed.avi" --label depan --t0 14.5 --t1 16.8 --segment samping:22.0:23.7 --show
python 09_evaluate.py
```
