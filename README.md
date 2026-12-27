# Praktikum Iterasi Prompt LLM: Konversi Log Server ke JSON Terstruktur

- **Nama:** Reyhana Alya Roren
- **NIM:** 312310089
- **Studi Kasus:** Kasus A — Konversi Log Server ke JSON Terstruktur
- **Model LLM:** GPT-6.2 Sol (High) via ChatGPT
- **Tools:** Python, Visual Studio Code, GitHub
- **Skema Wajib:** `{timestamp, level, service, error_code, retryable}`

---

## 1. Dataset Pengujian

Dataset terdiri dari **3 kasus normal** dan **2 edge case** berupa simulasi log dari berbagai layanan backend.

| ID | Kategori | Log Server Mentah |
|---|---|---|
| **S1** | Normal | `2026-12-27T08:00:00Z ERROR service=auth error_code=AUTH_401 retryable=false message="Invalid access token"` |
| **S2** | Normal | `2026-12-27T08:01:00Z ERROR service=payment error_code=PAY_503 retryable=true message="Service unavailable"` |
| **S3** | Normal | `2026-12-27T08:02:00Z WARN service=database error_code=DB_408 retryable=true message="Connection timeout"` |
| **S4** | Edge Case — Tanpa kode error | `2026-12-27T08:03:00Z ERROR service=storage retryable=false message="File not found"` |
| **S5** | Edge Case — Format tidak standar | `2026-12-27 08:04:00 UTC \| notification \| ERR \| retry: yes \| Message delivery failed` |

Dataset lengkap tersedia pada file [`dataset.txt`](dataset.txt).

---

## 2. Iterasi Prompt dan Output LLM

> Seluruh prompt V1–V4 tersedia pada file [`prompts.txt`](prompts.txt), sedangkan 20 output mentah hasil pengujian tersedia di folder [`outputs/`](outputs/).

### V1 — Baseline Zero-Shot

- **Parameter:** Default
- **Pendekatan:** Instruksi sederhana tanpa definisi skema dan contoh output.
- **Prompt:**

```text
Ubah log server berikut menjadi JSON.

[INPUT LOG]
```

**Contoh Output S1:**

```json
{
  "timestamp": "2026-12-27T08:00:00Z",
  "level": "ERROR",
  "service": "auth",
  "error_code": "AUTH_401",
  "retryable": false,
  "message": "Invalid access token"
}
```

**Hasil:** Seluruh output berhasil diproses menggunakan `json.loads()`, tetapi tidak memenuhi skema yang ditentukan. Pada S1 terdapat field tambahan berupa `message`.

![Pengujian V1](screenshots/v1_data1.png)

[Output lengkap V1 Data 1](outputs/V1-1.txt)

### V2 — Struktur dan Skema

- **Parameter:** Default
- **Pendekatan:** Penambahan definisi skema, tipe data, delimiter input, dan aturan format output.
- **Prompt:**

```text
Konversikan log server berikut menjadi satu objek JSON yang valid.

Gunakan skema berikut:
- timestamp: string dengan format ISO 8601 UTC.
- level: string (INFO, WARN, ERROR, atau DEBUG).
- service: string.
- error_code: string atau null.
- retryable: boolean atau null.

Output hanya berisi objek JSON tanpa Markdown, penjelasan, atau field tambahan.

Input:
"""
[INPUT LOG]
"""
```

**Hasil:** Seluruh output memenuhi skema dan memiliki nilai yang sesuai dengan hasil yang diharapkan.

**Akurasi: 5/5 (100%)**

![Pengujian V2](screenshots/v2_data1.png)

[Output lengkap V2 Data 1](outputs/V2-1.txt)

### V3 — Role dan Few-Shot

- **Parameter:** Default
- **Pendekatan:** Penambahan persona Senior Site Reliability Engineer (SRE) dan dua contoh pasangan input-output yang mencakup edge case.
- **Prompt lengkap:** [`prompts.txt`](prompts.txt)

**Contoh Output S1:**

```json
{"timestamp":"2026-12-27T08:00:00Z","level":"ERROR","service":"auth","error_code":"AUTH_401","retryable":false}
```

**Hasil:** Penambahan persona dan contoh few-shot mempertahankan kesesuaian struktur serta ketepatan nilai pada seluruh sampel.

**Akurasi: 5/5 (100%)**

![Pengujian V3](screenshots/v3_data1.png)

[Output lengkap V3 Data 1](outputs/V3-1.txt)

### V4 — Optimasi Penalaran dan Aturan Fallback

- **Parameter:** Default. Temperature tidak diatur secara manual karena pengujian menggunakan antarmuka ChatGPT.
- **Pendekatan:** Penambahan aturan verifikasi, normalisasi data, dan penanganan field yang tidak tersedia.
- **Prompt lengkap:** [`prompts.txt`](prompts.txt)

**Aturan yang ditambahkan:**

1. Identifikasi setiap field berdasarkan informasi pada log.
2. Normalisasi timestamp ke format ISO 8601 UTC.
3. Normalisasi ERR menjadi ERROR.
4. Konversikan yes/no menjadi true/false.
5. Gunakan null jika error_code atau retryable tidak tersedia.
6. Jangan mengarang informasi yang tidak tersedia.
7. Periksa kelengkapan field, tipe data, dan sintaks JSON.
8. Pastikan output dapat diproses menggunakan `json.loads()`.

**Hasil:** Seluruh sampel berhasil dikonversi sesuai skema, termasuk kedua edge case.

**Akurasi: 5/5 (100%)**

![Pengujian V4](screenshots/v4_data1.png)

**Output lengkap V4:**

- [Data 1 — Auth](outputs/V4-1.txt)
- [Data 2 — Payment](outputs/V4-2.txt)
- [Data 3 — Database](outputs/V4-3.txt)
- [Data 4 — Storage](outputs/V4-4.txt)
- [Data 5 — Notification](outputs/V4-5.txt)

---

## 3. Evaluasi dan Validasi Output

Pengujian dilakukan menggunakan program Python pada file [`validasi.py`](validasi.py). Setiap versi prompt diuji menggunakan lima sampel yang sama sehingga menghasilkan total 20 output.

Indikator evaluasi meliputi:

- **Parsing JSON:** Keberhasilan output diproses menggunakan `json.loads()`.
- **Kepatuhan Skema:** Kesesuaian field dan tipe data dengan skema yang ditentukan.
- **Akurasi Output:** Kesesuaian seluruh nilai JSON dengan hasil yang diharapkan.
- **Akurasi Edge Case:** Ketepatan output pada sampel S4 dan S5.

### Hasil Validasi Otomatis

![Hasil Validasi Python](screenshots/hasil_validasi_1.png)

![Hasil Validasi Python](screenshots/hasil_validasi_2.png)

Hasil validasi lengkap tersedia pada file [`hasil_evaluasi.txt`](hasil_evaluasi.txt).

---

## 4. Tabel Perbandingan Metrik

| Versi Prompt | Lolos Parsing JSON | Kepatuhan Skema | Output Akurat | Akurasi Edge Case | Akurasi Total |
|---|---:|---:|---:|---:|---:|
| **V1 — Baseline** | 5/5 | 0/5 | 0/5 | 0/2 | **0%** |
| **V2 — Struktur dan Skema** | 5/5 | 5/5 | 5/5 | 2/2 | **100%** |
| **V3 — Role dan Few-Shot** | 5/5 | 5/5 | 5/5 | 2/2 | **100%** |
| **V4 — Optimasi Penalaran** | 5/5 | 5/5 | 5/5 | 2/2 | **100%** |

### Analisis Perbandingan

| Versi | Hasil Evaluasi |
|---|---|
| **V1** | Output dapat diproses sebagai JSON, tetapi tidak sesuai dengan skema yang ditentukan. |
| **V2** | Definisi skema dan aturan format output meningkatkan akurasi sebesar 100 poin persentase. |
| **V3** | Penambahan persona dan contoh few-shot mempertahankan akurasi sebesar 100%. |
| **V4** | Aturan verifikasi dan fallback mempertahankan akurasi sebesar 100% pada seluruh sampel. |

---

## 5. Struktur Repositori

```text
llm-prompt-engineering/
├── outputs/
│   ├── V1-1.txt sampai V1-5.txt
│   ├── V2-1.txt sampai V2-5.txt
│   ├── V3-1.txt sampai V3-5.txt
│   └── V4-1.txt sampai V4-5.txt
├── screenshots/
│   ├── v1_data1.png
│   ├── v2_data1.png
│   ├── v3_data1.png
│   ├── v4_data1.png
│   └── hasil_validasi.png
├── dataset.txt
├── prompts.txt
├── validasi.py
├── hasil_evaluasi.txt
└── README.md
```

---

## 6. Cara Menjalankan Program

Pastikan Python sudah terpasang pada perangkat.

Buka terminal pada direktori proyek, kemudian jalankan:

```bash
python validasi.py
```

Program akan menampilkan jumlah data yang diuji, keberhasilan parsing, kepatuhan skema, jumlah output akurat, dan persentase akurasi setiap versi prompt.

---

## 7. Kesimpulan

Berdasarkan hasil pengujian, penambahan struktur dan definisi skema pada V2 memberikan peningkatan akurasi terbesar, yaitu dari 0% menjadi 100%. Penambahan persona, contoh few-shot, serta aturan verifikasi pada V3 dan V4 mempertahankan akurasi sebesar 100% pada kelima sampel pengujian. Hasil ini memperlihatkan bahwa instruksi yang spesifik dan terstruktur berperan penting dalam menghasilkan output LLM yang sesuai dengan skema dan kebutuhan pengolahan data otomatis. Pengaruh tambahan V3 dan V4 terhadap akurasi belum dapat dibedakan karena seluruh sampel sudah berhasil pada V2.
