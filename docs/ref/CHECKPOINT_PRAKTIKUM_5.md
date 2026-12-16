# Lembar Hasil & Checkpoint Praktikum 5 — Fitur dan Pengujian Sistem Voting
**Program Studi:** S1 Teknik Informatika — Fakultas Teknik — Universitas Tadulako  
**Mata Kuliah:** Sistem Komputasi Terdistribusi (F09252022)  
**Kelompok / Paket Aturan:** Kelompok 10 / Paket A  

---

## 1. Lembar Hasil Praktikum 5

| Butir yang Dicatat | Hasil Pengamatan Kelompok |
| :--- | :--- |
| **Nama dan anggota kelompok** | Abraham Renatus (F55124077), Moh. Faqih Al Habsyi (F55124080), Hadid Hidayah (F55124041) |
| **Nomor kelompok dan paket aturan** | **`Kelompok 10 / Paket A`** *(4 kandidat, pemilih `TI001`–`TI150`, catatan persentase tiap kandidat dipisah `\|`)* |
| **Sesi 1 — Melengkapi tiga fitur** | |
| **Kode awal: suara sebelum dibuka / TPS gadungan** | **`diterima`** (`{"diterima":true,"alasan":null,"seq":1}` untuk `TI001`) **/** **`kode 201`** *(5 baris `201`, `total_suara: 6`, `tps-gadungan: 5`)* |
| **Fitur 1: sebelum dibuka / dibuka / ditutup** | **`ditolak: pemungutan belum dibuka` / `diterima` (`seq: 2`) / `ditolak: pemungutan sudah ditutup`** |
| **Fitur 2: TPS gadungan / antre token keliru / dibetulkan** | **`kode 401 ("token TPS salah")` / `antre: 1` (`terkirim: 4`, log `401`) / `antre: 0` (`terkirim: 5`, `total_suara: 15`)** |
| **Fitur 3: kalimat catatan di papan hasil** | **`Kandidat 1: 39.4% \| Kandidat 2: 27.3% \| Kandidat 3: 12.1% \| Kandidat 4: 21.2%`** *(pada C.6; uji awal 1 suara ke Kandidat 4: `Kandidat 4: 100.0%`)* |
| **Uji menyeluruh: kiriman ganda / pemilih ganda** | **`0 / 0`** *(`masuk: 70`, `diterima: 33`, `ditolak: 37`, `antre: 0`, `terkirim: 33`, `total_suara: 33`)* |
| **Hasil `uji_urutan.py`** | **`LULUS`** *(`Lamport clock : LULUS`, `0` terbalik Lamport; `Timestamp fisik : GAGAL, 14 pesan tercatat diterima sebelum dikirim`)* |
| **Sesi 2 — Mengukur dan menguji** | |
| **Ukur 1, jeda 2 rombongan 20: throughput / p50 / p95** | **`4.2 suara/detik` / `10.79 s` / `19.92 s`** *(maks `22.17 s`, total selesai `35.8 dtk`, laju terima `11.0 suara/detik`)* |
| **Ukur 2, jeda 0.5 rombongan 20: throughput / p50 / p95** | **`6.0 suara/detik` / `8.27 s` / `13.15 s`** *(maks `14.10 s`, total selesai `24.8 dtk`, laju terima `14.0 suara/detik`)* |
| **Ukur 2, jeda 2 rombongan 100: throughput / p50 / p95** | **`5.5 suara/detik` / `9.78 s` / `13.14 s`** *(maks `13.48 s`, total selesai `27.3 dtk`, laju terima `8.2 suara/detik`)* |
| **Ukur 3: masuk / ditolak / disetor / disaring** | **`68 / 29 / 39 / 42.6%`** *(latensi: `p50 1.10 s \| p95 2.07 s \| maks 2.24 s`)* |
| **Partisi, sebelum diputus: diterima / menunggu / disetor** | **`39 / 0 / 39`** *(masuk `71`, ditolak `32`)* |
| **Partisi, terputus 30 detik** | **`50 / 11 / 39`** *(diukur ±35 dtk; masuk `89`, ditolak `39`)* |
| **Partisi, terputus 60 detik** | **`59 / 20 / 39`** *(masuk `106`, ditolak `47`)* |
| **Partisi, tersambung kembali** | **`60 / 0 / 60`** *(masuk `119`, ditolak `59`)* |
| **Partisi, di pusat: total / kiriman ganda / pemilih ganda** | **`60 / 0 / 0`** |
| **Partisi: latensi p50 / p95 / maksimum** | **`1.51 s` / `66.46 s` / `68.41 s`** *(plus `uji_urutan.py`: `Lamport clock : LULUS`, `0` terbalik Lamport, `36` terbalik fisik)* |
| **Tugas** | |
| **Tugas 2: suara diterima TPS setelah pusat menutup** | **`9–10` suara** *(`seq=69..77` pasti setelah tutup; `seq=68` tepat di detik penutupan; seluruh `17` suara antrean ikut dihitung `60 -> 77`)* |
| **Tugas 3: jawaban TPS setelah di-restart saat terputus** | **`{"diterima":false,"alasan":"pemungutan belum dibuka","seq":null}`** *(`pemungutan` di `/status` menjadi `"belum ada pengumuman"`)* |
| **Tugas 5: pengaturan pilihan dan throughput-nya** | **`SETOR_TIAP_S=0.5` dan `SETOR_MAKS=100` \| `5.8 suara/detik`** *(`p50 10.65 s \| p95 12.97 s \| maks 13.05 s`, selesai `26.0 dtk`)* |
| **Tugas 6: kiriman ganda dengan `IDEMPOTEN=0`** | **`30`** *(`total_suara: 68` dari `38` suara sah TPS, `pemilih_ganda: 0`, dengan `IDEMPOTEN=0` dan `LAMBAT_PERSEN=30`)* |
| **Kendala yang ditemui dan cara mengatasinya** | 1. **Resolusi `localhost` IPv6 (`::1`) di Windows Docker Desktop:** akses ke `http://localhost:8080/...` sempat timeout sehingga diganti `http://127.0.0.1:8080/bilik` dan `127.0.0.1:8080/status`.<br>2. **Urutan reset antar-host saat `voter-sim` menyala:** suara sisa dari Laptop A sempat masuk 2 suara ke Laptop B sebelum reset Sesi 2; diatasi dengan selalu menghentikan/reset Laptop A (`down -v`) lebih dulu sebelum me-reset Laptop B.<br>3. **Isolasi uji partisi 60 detik pada Laptop A:** jalur ke Laptop B diputus selektif memakai `tailscale down` dan dipulihkan dengan `tailscale up` agar koneksi internet utama di Laptop A tidak ikut terputus. |

---

## 2. Jawaban Tugas Checkpoint (Tugas 2, 3, 5, 6, 7)

### Tugas 2 — Menutup Pemungutan Saat Laptop A Terputus
- **Banyaknya suara diterima TPS setelah pusat menutup:** Pada `cloud-api` Laptop B, event `umumkan` (`"pemungutan": "tutup"`) tercatat pada **`lamport: 788`**, `fisik: 1794474111655` (~`0,3–0,6 dtk` di belakang jam Laptop A berdasarkan pencocokan `seq=61`). Dari 17 suara (`seq=61..77`) yang diterima selama partisi:
  - `seq=61..67` (`1794474089396`–`1794474109778`) masuk sebelum `Tutup`.
  - `seq=68` (`1794474111824`) masuk tepat di sekitar detik tombol `Tutup` diklik.
  - **`seq=69..77` (`9` suara**, `1794474117872`–`1794474154509`) masuk **setelah** pusat menutup pemungutan (total **9–10 suara**).
- **Apakah ikut dihitung?** **Ya**, seluruh `17` suara antrean disetor setelah `tailscale up` dan ikut terhitung di Pusat Rekap (`total_suara` naik dari `60` menjadi **`77`**, `/status`: `diterima: 77, antre: 0, terkirim: 77`).
- **Potongan log `grep -B3 -A3 terima-pengumuman /log/edge-api.jsonl`:**
  ```json
  {"service": "edge-api", "event": "kirim", "lamport": 1058, "fisik": 1794474163357, "ke": "cloud-api", "seq": 61, "coba": 1}
  {"service": "edge-api", "event": "terima-balasan", "lamport": 1061, "fisik": 1794474164061, "dari": "cloud-api", "dari_lamport": 1060, "seq": 61, "coba": 1}
  {"service": "edge-api", "event": "terima-pengumuman", "lamport": 1062, "fisik": 1794474164169, "dari": "cloud-api", "dari_lamport": 788, "pemungutan": "tutup"}
  {"service": "edge-api", "event": "kirim", "lamport": 1063, "fisik": 1794474164423, "ke": "cloud-api", "seq": 62, "coba": 1}
  {"service": "edge-api", "event": "terima", "lamport": 1064, "fisik": 1794474165115, "dari": "voter-sim", "dari_lamport": 1060, "pemilih_id": "TI107"}
  {"service": "edge-api", "event": "tolak", "lamport": 1065, "fisik": 1794474165216, "alasan": "pemungutan sudah ditutup"}
  ```
  Event `simpan` terakhir sebelum tutup (`seq=77`) tercatat di **`lamport: 1031`**. Setelah jaringan pulih, `terima-pengumuman` (`tutup`) tiba di **`lamport: 1062`** (`dari_lamport: 788`), tepat sebelum penolakan pertama **`tolak` (`lamport: 1065`)**.
- **Analisis keabsahan suara:** Menurut aturan **otonomi edge**, suara sah saat diterima TPS karena TPS memutus ketergantungan jaringan dan masih berpegang pada pengumuman `"buka"` terakhirnya. Namun menurut **batas waktu global**, suara itu datang sesudah panitia menutup pemungutan; perbedaan ini merupakan konsekuensi *eventual consistency* saat sistem mengutamakan ketersediaan (*availability*) selama partisi.

### Tugas 3 — Restart `edge-api` Saat Terputus
- **Jawaban TPS:** Ketika `edge-api` di-restart saat `tailscale down` dan dikirim suara `TI149` (pilihan `1`), TPS menjawab:
  `{"diterima":false,"alasan":"pemungutan belum dibuka","seq":null}` (`/status` menampilkan `"pemungutan":"belum ada pengumuman"`).
- **Penyebab (`skt-voting/laptop-a/edge-api/pengumuman.py`):**
  - Baris **13** menginisialisasi `status = {"pemungutan": "belum ada pengumuman"}` hanya di memori RAM Python.
  - Baris **26** memperbarui `status["pemungutan"] = pesan["pemungutan"]` hanya saat pesan MQTT datang dari broker di `CLOUD_HOST` (baris **34**). Saat `edge-api` restart tanpa koneksi ke Laptop B, status kembali ke nilai awal `"belum ada pengumuman"`.
- **Usulan perbaikan:** Simpan status pemungutan terakhir ke database SQLite persisten di `tps_db.py` (volume `/data`) tiap kali `_saat_pesan` berjalan, lalu muat kembali nilai tersebut dari SQLite saat `pengumuman.py` startup.

### Tugas 5 — Pengaturan Penyetor Pilihan (`SETOR_TIAP_S=0.5`, `SETOR_MAKS=100`)
- **Hasil pengukuran beban 150 suara:**
  - Laju terima TPS: `10.4 suara/detik` | Semua sampai di pusat: `26.0 detik` | **Throughput:** **`5.8 suara/detik`**
  - Latensi: **`p50 10.65 s` | `p95 12.97 s` | `maks 13.05 s`**
- **Untung & rugi dibanding `(2/20)`, `(0.5/20)`, dan `(2/100)`:**
  - **Keuntungan:** menghasilkan **`p95` (`12.97 s`) dan `maks` (`13.05 s`) terendah** karena batch besar + jeda pendek menghapus jeda tunggu panjang antargelombang.
  - **Kerugian / batas:** *throughput* (`5.8 suara/detik`) tidak melampaui `0.5/20` (`6.0 suara/detik`) dan `p50` (`10.65 s`) justru sedikit lebih tinggi, karena penyetor tetap mengirim suara **satu per satu secara sekuensial lewat HTTP** dan berbagi kunci SQLite dengan penerima suara, sehingga *bottleneck* berpindah ke waktu *round-trip* HTTP per suara.

### Tugas 6 — Uji Partisi dengan `IDEMPOTEN=0` dan `LAMBAT_PERSEN=30`
- **Angka pengamatan:**
  - Sebelum partisi (20 detik awal): TPS `terkirim: 8`, Pusat `/rekap`: `total_suara: 21`, **`kiriman_ganda: 12`**.
  - Setelah partisi 60 detik dan antrean pulih: TPS `/status` mencatat `masuk: 75, diterima: 38, ditolak: 37, antre: 0, terkirim: 38`, sedangkan Pusat `/rekap` mencatat **`total_suara: 68`**, **`kiriman_ganda: 30`**, `pemilih_ganda: 0`.
  - Contoh bukti log `edge-api`: `WARNING: SETOR seq=37 coba=1 -> timeout, kirim ulang` diikuti `INFO: SETOR seq=37 coba=2 -> 201 {"tersimpan":true,"duplikat":false,"lamport":556}`.
- **Mengapa buffer TPS saja tidak cukup:** Buffer lokal + *retry* di TPS hanya menjamin pengiriman ***at-least-once*** (*setidaknya sekali sampai*). Ketika `cloud-api` sudah menyimpan suara tetapi balasannya lambat (`LAMBAT_MS=1500` > `TIMEOUT_S=1`), TPS mengira pengiriman gagal lalu mengirim ulang. Tanpa **idempotensi di sisi penerima** (`IDEMPOTEN=1` yang menolak duplikat berdasarkan `request_id`), setiap *retry* tercatat sebagai suara baru (`30` kiriman ganda).

