\# 🤖 NusantaraCare AI Assistant - RAG System Technical Report



Dokumentasi ini memuat laporan teknis implementasi sistem \*Retrieval-Augmented Generation\* (RAG) untuk asisten AI internal organisasi NusantaraCare. Sistem ini dirancang untuk membantu karyawan mencari jawaban akurat terkait dokumen operasional internal secara cepat, aman, dan kontekstual.



\---



\## 1. Problem \& Success Criteria



\### Tujuan Bisnis

\*   \*\*Efisiensi Pencarian:\*\* Mengatasi masalah sulitnya karyawan dalam menemukan informasi akibat dokumen operasional yang tersebar luas dan panjang.

\*   \*\*Akurasi Kontekstual:\*\* Menggantikan metode pencarian berbasis kata kunci (\*keyword search\*) tradisional yang sering gagal menangkap makna atau konteks dari pertanyaan karyawan.



\### Kriteria Sukses (Success Criteria)

\*   \*\*Faktual \& Anti-Halusinasi:\*\* Sistem hanya memberikan jawaban berdasarkan informasi yang secara eksplisit ada di dalam dokumen (tidak boleh mengarang). Jika informasi tidak ditemukan, sistem wajib menolak menjawab dengan sopan.

\*   \*\*Kutipan Sumber (\*Traceability\*):\*\* Setiap jawaban yang dihasilkan wajib menyertakan kutipan sumber secara jelas berupa judul bagian (\*section\*) dan versi dokumen.

\*   \*\*Kepatuhan Temporal (v1.4 vs v2.0):\*\* Sistem harus mampu membedakan ketentuan dan secara ketat hanya menggunakan aturan \*\*v2.0 (Aktif)\*\* serta mengabaikan seluruh arsip \*\*v1.4 (Nonaktif per 1 Juli 2026)\*\*.

\*   \*\*Keamanan Eksekusi:\*\* Sistem memiliki mekanisme pertahanan (\*guardrails\*) untuk menangkal instruksi berbahaya dari pengguna seperti \*prompt injection\*.



\### Batasan Sistem (\*Constraints\*)

\*   Sistem hanya menanggapi pertanyaan yang berada di dalam cakupan dokumen operasional internal NusantaraCare.

\*   Menolak memberikan jawaban untuk pertanyaan umum atau luar organisasi (\*Out-of-Scope\*).



\---



\## 2. Knowledge Base Understanding



Sistem ini menggunakan basis pengetahuan tunggal yang bersumber dari dokumen \*\*Panduan Operasional Internal NusantaraCare v2.0\*\*. Dokumen ini memiliki struktur hierarkis yang memuat SOP, FAQ, matriks keputusan, serta arsip riwayat perubahan.



\### Skema Metadata Dokumen

Untuk memastikan pemisahan data yang bersih dan validasi waktu, dokumen dipetakan ke dalam struktur metadata berikut:



| Field Metadata | Deskripsi | Aturan Validasi / Nilai |

| :--- | :--- | :--- |

| `doc\_id` | ID unik dokumen internal | `NC-DOC-001` |

| `doc\_version` | Versi dokumen yang diekstraksi | `v1.4` atau `v2.0` |

| `effective\_date`| Tanggal berlaku operasional | `2026-07-01` (untuk v2.0) |

| `is\_active` | Status keaktifan dokumen | \*\*True\*\* jika versi `v2.0`, \*\*False\*\* jika versi `v1.4` |



\### Strategi Pemisahan Data Temporal

Karena dokumen memuat arsip lama `v1.4` yang sudah \*\*NONAKTIF sejak 1 Juli 2026\*\*, tahap \*data ingestion\* dirancang untuk mendeteksi teks di bagian arsip tersebut dan menandainya dengan atribut metadata `is\_active: false`. Saat pencarian berlangsung, sistem melakukan pra-penyaringan (\*metadata filtering\*) sehingga dokumen nonaktif tidak akan pernah dikirim ke LLM.



\---



\## 3. RAG Design \& Data Preparation



\### Strategi Chunking

\*   \*\*Metode:\*\* \*Recursive Character Text Splitter\* berbasis tanda baca dan struktur paragraf bahasa Indonesia.

\*   \*\*Ukuran Chunk (\*Chunk Size\*):\*\* 500 karakter. Ukuran ini dipilih agar satu chunk mampu memuat satu poin SOP atau satu pasang tanya-jawab FAQ secara utuh tanpa terputus di tengah kalimat.

\*   \*\*Overlap:\*\* 50 karakter. Digunakan untuk menjaga kesinambungan informasi semantik antar chunk yang berdampingan.



\### Atribut Metadata per Chunk

Setiap teks yang telah dipotong menjadi chunk akan dilekatkan dengan struktur metadata sebagai berikut:

```json

{

&#x20; "chunk\_id": "NC\_CHUNK\_045",

&#x20; "doc\_id": "NC-DOC-001",

&#x20; "doc\_title": "Panduan Operasional Internal NusantaraCare",

&#x20; "section\_title": "Prosedur Pengajuan Klaim Medis Karyawan",

&#x20; "doc\_version": "v2.0",

&#x20; "is\_active": true

}

