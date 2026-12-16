# Bukti Uji

Keluaran terminal dan tangkapan layar pengujian, sesuai Lampiran C laporan. Kode U pada nama berkas adalah ID uji pada Tabel B.1 (Lampiran B): U2 uji fungsional, U3 pengukuran latency dan throughput, U5 uji partisi.

| Berkas | Isi | Hasil |
|---|---|---|
| `uji-lokal-smoke.log` | `tests/smoke.py` di satu laptop | `lulus=23/23` |
| `uji-lokal-rekap.log` | respons `/rekap` setelah segel terbuka (satu laptop) | – |
| `lingkungan-ping-a-ke-b.log` | `tailscale ping` Laptop A ke Laptop B | – |
| `spesifikasi-laptop-b.png` | keluaran perintah spesifikasi perangkat Laptop B | – |
| `uji2laptop-U2-smoke.log` | uji fungsional dua laptop, percobaan pertama: `edge-api` Laptop A dinyalakan sebelum broker MQTT Laptop B hidup (subbab 6.1) | `lulus=14/23` |
| `uji2laptop-U2-smoke-ulang.log` | uji fungsional dua laptop setelah Laptop B dinyalakan lebih dulu | `lulus=23/23` |
| `uji2laptop-U5-partisi-segel.log` | uji partisi P1 (subbab 7.3) | `lulus=11/11` |
| `uji2laptop-U5-partisi-segel-ulang.log` | uji partisi P2 (subbab 7.3) | `lulus=11/11` |
| `uji2laptop-U3-beban150.log` | pengukuran 150 suara di dua laptop (Tabel 6.2) | – |
| `uji1laptop-U3-s2-1..3.log`, `uji1laptop-U3-s05-1..3.log` | pengukuran satu laptop dengan tunda 58 ms (`tests/uji_u3_satu_laptop.py`, Tabel 6.3); metode di `uji1laptop-U3-METODE.md` | ringkasan `uji1laptop-U3-ringkasan.json` |
| `tangkapan-layar/` | tangkapan layar satu laptop (`lokal-*-1366x768.png`) dan dua laptop (`dua-*.jpeg`) | – |
