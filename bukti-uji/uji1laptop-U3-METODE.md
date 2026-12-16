# U3 satu laptop (6 Desember 2026)

Laptop B tidak tersedia, jadi pengukuran 150 suara diulang di Laptop A saja. `edge-api`, `cloud-api`, dan `mosquitto` jalan di Docker dengan proyek compose baru untuk setiap ulangan, jadi pusat dan TPS selalu mulai kosong. Jalur TPS ke pusat diberi tunda 58 ms dengan `tc netem` di antarmuka keluar `cloud-api`; nilai ini dari ping Tailscale A ke B (`lingkungan-ping-a-ke-b.log`). Alat ukurnya `ukur_voting.py beban 150`, sama dengan U3 dua laptop.

Ada dua konfigurasi, masing-masing 3 ulangan:

- `s2`: `SETOR_TIAP_S=2`, `SETOR_MAKS=20` (bawaan, dari `laptop-a/.env`)
- `s05`: `SETOR_TIAP_S=0.5`, `SETOR_MAKS=20` (lewat `tests/compose.setor05.yml`)

Untuk menjalankan: `python tests/uji_u3_satu_laptop.py s2 2 1 3`, lalu `python tests/uji_u3_satu_laptop.py s05 0.5 1 3`. Ringkasan dibuat dengan `python tests/ringkas_u3_satu_laptop.py`, keluarannya `uji1laptop-U3-ringkasan.json`.

Hasil ini bukan jalur dua laptop: tundanya tetap, sedangkan Wi-Fi dan Tailscale yang asli berubah-ubah.
