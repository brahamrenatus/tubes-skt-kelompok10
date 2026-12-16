# Pemilihan Ketua Himpunan dengan Hasil Tersegel

Tugas Besar Sistem Komputasi Terdistribusi, Kelompok 10, Universitas Tadulako.

Anggota kelompok:

- Abraham Renatus (F55124077)
- Moh. Faqih Al Habsyi (F55124080)
- Hadid Hidayah (F55124041)

Aplikasi voting berbasis Edge–Cloud pada dua laptop: TPS (edge) di Laptop A dan pusat rekap (cloud) di Laptop B.

## Aturan unik: Hasil Tersegel

Selama segel tertutup, pusat hanya menampilkan jumlah total suara. Perolehan per kandidat (di `/rekap`, Papan Hasil, dan pilihan pada daftar `GET /suara`) baru dibuka bila pemungutan sudah ditutup panitia dan setiap TPS dalam `DAFTAR_TPS` sudah mengirim laporan antrean sesudah waktu penutupan dengan `antre = 0`. Aturan ini mencegah hasil sementara memengaruhi pemilih yang belum memilih dan mencegah pengumuman hasil yang belum lengkap saat jaringan putus.

Keputusan segel ada di Cloud: `laptop-b/cloud-api/penyimpanan.py`, fungsi `_alasan_segel`. Edge melapor sisa antrean setiap putaran penyetor: `laptop-a/edge-api/kirim.py`, fungsi `lapor_antrean`.

## Arsitektur

![Arsitektur Edge–Cloud dua host](docs/diagram/arsitektur.svg)

| Host | Peran | Layanan (kontainer) | Port host → kontainer | Penyimpanan |
|---|---|---|---|---|
| Laptop A | Edge / TPS | `edge-api` | 8080 → 8000 | volume `data-tps` (`/data/tps.db`), `log-a` |
| Laptop A | Edge / TPS | `voter-sim` | – | `log-a` |
| Laptop B | Cloud / Pusat | `cloud-api` | 9090 → 8000 | volume `data-pusat` (`/data/pusat.db`), `log-b` |
| Laptop B | Cloud / Pusat | `mosquitto` | 1883 → 1883 | – |

Alamat Tailscale: Laptop A `100.97.9.88` (`desktop-1ict42i`), Laptop B `100.82.137.41` (`desktop-e4v1oib`).

## Cara menjalankan

Laptop B dinyalakan lebih dulu, baru Laptop A.

1. Salin `laptop-b/.env.example` menjadi `laptop-b/.env` dan `laptop-a/.env.example` menjadi `laptop-a/.env`. Isi `TPS_TOKEN` yang sama di keduanya, dan isi `CLOUD_HOST` di Laptop A dengan IP Laptop B.
2. Laptop B:

   ```bash
   cd laptop-b
   docker compose up -d --build
   ```

   Buka `http://localhost:9090/papan`.
3. Laptop A:

   ```bash
   cd laptop-a
   docker compose up -d --build
   ```

   Buka `http://127.0.0.1:8080/bilik`.
4. Panitia menekan **Buka** di Papan Hasil.

## Pengujian

Perintah uji ada di `tests/`. Prosedur lengkapnya ada di Lampiran B laporan.

- Uji fungsional otomatis (`tests/smoke.py`), dijalankan di Laptop A setelah data kedua laptop direset (`docker compose down -v`), Laptop B dinyalakan (`up -d`), lalu `edge-api` Laptop A dinyalakan (`docker compose up -d --build edge-api`, tanpa `voter-sim`):

  ```bash
  python tests/smoke.py --cloud http://<IP B>:9090
  ```

- Uji partisi jaringan (`tests/uji_partisi_segel.py`), dijalankan di Laptop A dua kali: pada P1, Tutup ditekan sesudah jaringan pulih; pada P2, Tutup ditekan selama jaringan putus. Skrip menjalankan `tailscale down` dan `tailscale up` sendiri.

  ```bash
  python tests/uji_partisi_segel.py --cloud http://<IP B>:9090 --putus 90
  ```

- Pengukuran latency dan throughput, dijalankan di folder `laptop-a` setelah data direset dan pemungutan dibuka di Papan Hasil:

  ```bash
  docker compose exec edge-api python ukur_voting.py beban 150
  ```

  Pengukuran satu laptop dengan tunda jaringan 58 ms memakai `tests/uji_u3_satu_laptop.py`.

Ringkasan hasil:

- Aplikasi voting Edge–Cloud berjalan dari pembukaan pemungutan, pemberian suara, penyetoran ke pusat, hingga rekap, dengan TPS di Laptop A dan pusat rekap di Laptop B. Pada uji lokal satu laptop, 23 dari 23 pemeriksaan fungsional otomatis lulus.
- Aturan unik Hasil Tersegel sudah diimplementasikan di Cloud (`_alasan_segel`) dengan laporan antrean dari Edge (`lapor_antrean`), dan teruji secara lokal: perolehan tersegel selama dibuka, lalu terbuka setelah ditutup dan TPS melapor `antre=0`.
- Di dua laptop lewat Tailscale, uji fungsional lulus 23/23 setelah Laptop B dinyalakan lebih dulu, dan uji partisi P1 dan P2 masing-masing lulus 11/11 tanpa suara hilang atau ganda.

Keluaran terminal setiap uji ada di `bukti-uji/`, dan tangkapan layar Bilik Suara dan Papan Hasil ada di `bukti-uji/tangkapan-layar/`.

## Isi repositori

| Folder / berkas | Isi |
|---|---|
| `laptop-a/` | Host 1 (Edge/TPS): `docker-compose.yml`, `.env.example`, `edge-api/`, `voter-sim/` |
| `laptop-b/` | Host 2 (Cloud/Pusat): `docker-compose.yml`, `.env.example`, `cloud-api/`, `mosquitto/` |
| `tests/` | Uji fungsional otomatis (`smoke.py`), skrip uji partisi dan kinerja, override Compose uji lokal |
| `bukti-uji/` | Keluaran terminal setiap uji; daftar berkas dan hasilnya di `bukti-uji/README.md` |
| `bukti-uji/tangkapan-layar/` | Tangkapan layar uji satu laptop (`lokal-*-1366x768.png`) dan dua laptop (`dua-*.jpeg`) |
| `docs/laporan/Laporan_Tubes_SKT_Kelompok10.pdf` | Laporan proyek |
| `docs/diagram/` | Diagram arsitektur dan alur data |
| `docs/ref/CHECKPOINT_PRAKTIKUM_5.md` | Lembar hasil Praktikum 5, dipakai sebagai data pembanding |

## Kode dasar

Kode dasar diambil dari hasil akhir Praktikum 5 kelompok yang sama, lalu ditambah aturan Hasil Tersegel.
