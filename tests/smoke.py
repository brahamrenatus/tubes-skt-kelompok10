"""Uji asap (smoke test) alur voting Edge-Cloud dari awal sampai rekap.

Menjalankan alur utama terhadap layanan yang sudah hidup, lalu mencetak satu
baris `Sx nama=nilai` per pemeriksaan dan ringkasan `lulus=N/M`.
Keluar 0 bila semua lulus, 1 bila ada yang gagal.

Pemakaian (dari root project, sesudah edge-api dan cloud-api hidup):
    python tests/smoke.py [--edge http://127.0.0.1:8080] [--cloud http://127.0.0.1:9090]

Prasyarat: data pusat dan TPS masih kosong (project Compose baru), karena
jumlah suara yang diharapkan dihitung dari awal.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request

hasil = []


def minta(metode, url, data=None, header=None):
    badan = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=badan, method=metode)
    req.add_header("Content-Type", "application/json")
    for k, v in (header or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            isi = r.read().decode()
            return r.status, isi
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def json_dari(metode, url, data=None, header=None):
    kode, isi = minta(metode, url, data, header)
    try:
        return kode, json.loads(isi)
    except ValueError:
        return kode, isi


def cek(nama, nilai, harapan):
    lulus = nilai == harapan
    hasil.append(lulus)
    print(f"{nama}={nilai} harapan={harapan} {'OK' if lulus else 'GAGAL'}")


def tunggu(fungsi, batas_s=30):
    akhir = time.time() + batas_s
    while time.time() < akhir:
        if fungsi():
            return True
        time.sleep(0.5)
    return False


def pilih(edge, pemilih_id, pilihan):
    _, j = json_dari("POST", f"{edge}/suara", {"pemilih_id": pemilih_id, "pilihan": pilihan})
    return j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edge", default="http://127.0.0.1:8080")
    ap.add_argument("--cloud", default="http://127.0.0.1:9090")
    a = ap.parse_args()
    edge, cloud = a.edge.rstrip("/"), a.cloud.rstrip("/")

    # S1 halaman pemilih dan papan hasil dapat dibuka
    cek("S1 bilik_http", minta("GET", f"{edge}/bilik")[0], 200)
    cek("S1 papan_http", minta("GET", f"{cloud}/papan")[0], 200)

    # S2 sebelum dibuka, suara ditolak di TPS
    cek("S2 sebelum_buka", pilih(edge, "TI150", 1).get("alasan"), "pemungutan belum dibuka")

    # S3 pusat membuka pemungutan, TPS menerima pengumuman lewat MQTT
    json_dari("POST", f"{cloud}/pemungutan/buka")
    sampai = tunggu(lambda: json_dari("GET", f"{edge}/status")[1].get("pemungutan") == "buka")
    cek("S3 tps_terima_buka", sampai, True)

    # S4 suara sah diterima; 10 pemilih TI001-TI010 dengan pilihan 1,2,3,4 bergiliran
    diterima = sum(1 for n in range(1, 11)
                   if pilih(edge, f"TI{n:03d}", (n - 1) % 4 + 1).get("diterima"))
    cek("S4 suara_sah_diterima", diterima, 10)

    # S5 pemilih yang sama memilih lagi -> ditolak
    cek("S5 pemilih_ganda", pilih(edge, "TI001", 2).get("alasan"), "pemilih sudah memilih")

    # S6 data tidak valid -> ditolak
    cek("S6 tidak_terdaftar", pilih(edge, "XX999", 1).get("alasan"), "pemilih tidak terdaftar")
    cek("S6 pilihan_tidak_sah", pilih(edge, "TI011", 9).get("alasan"), "pilihan tidak sah")

    # S7 antrean TPS tersetor ke pusat
    kosong = tunggu(lambda: json_dari("GET", f"{edge}/status")[1].get("antre") == 0)
    cek("S7 antre_kosong", kosong, True)
    st = json_dari("GET", f"{edge}/status")[1]
    cek("S7 terkirim", st.get("terkirim"), 10)

    # S8 rekap di pusat sesuai transaksi sah
    rk = json_dari("GET", f"{cloud}/rekap")[1]
    cek("S8 total_suara", rk.get("total_suara"), 10)
    cek("S8 kiriman_ganda", rk.get("kiriman_ganda"), 0)
    cek("S8 pemilih_ganda", rk.get("pemilih_ganda"), 0)
    # S8 aturan unik: selama pemungutan dibuka, perolehan tiap kandidat tersegel
    cek("S8 segel_saat_buka", rk.get("segel"), True)
    cek("S8 per_kandidat_tersegel", rk.get("per_kandidat"), {})
    cek("S8 alasan_segel", rk.get("alasan_segel"), "pemungutan belum ditutup")
    pilihan_terlihat = [b.get("pilihan") for b in json_dari("GET", f"{cloud}/suara")[1]
                        if b.get("pilihan") is not None]
    cek("S8 pilihan_di_daftar_suara", len(pilihan_terlihat), 0)

    # S9 TPS gadungan (token salah) ditolak pusat
    palsu = {"request_id": "smoke-gadungan", "tps_id": "tps-gadungan", "seq": 1,
             "pemilih_id": "TI099", "pilihan": 1, "waktu": 0}
    cek("S9 token_salah_http", minta("POST", f"{cloud}/suara", palsu,
                                     {"X-TPS-Token": "salah"})[0], 401)

    # S10 sesudah ditutup, TPS menolak suara baru
    json_dari("POST", f"{cloud}/pemungutan/tutup")
    tunggu(lambda: json_dari("GET", f"{edge}/status")[1].get("pemungutan") == "tutup")
    cek("S10 sesudah_tutup", pilih(edge, "TI020", 1).get("alasan"), "pemungutan sudah ditutup")

    # S11 aturan unik: sesudah ditutup dan TPS melapor antre = 0, segel terbuka
    terbuka = tunggu(lambda: json_dari("GET", f"{cloud}/rekap")[1].get("segel") is False)
    cek("S11 segel_terbuka", terbuka, True)
    rk = json_dari("GET", f"{cloud}/rekap")[1]
    cek("S11 per_kandidat", json.dumps(rk.get("per_kandidat"), sort_keys=True),
        json.dumps({"1": 3, "2": 3, "3": 2, "4": 2}, sort_keys=True))
    cek("S11 total_suara", rk.get("total_suara"), 10)

    # S12 laporan antrean palsu (token salah) ditolak pusat
    cek("S12 laporan_token_salah_http", minta("POST", f"{cloud}/laporan-tps",
        {"tps_id": "tps-1", "antre": 5, "diterima": 0}, {"X-TPS-Token": "salah"})[0], 401)

    print(f"lulus={sum(hasil)}/{len(hasil)}")
    return 0 if all(hasil) else 1


if __name__ == "__main__":
    sys.exit(main())
