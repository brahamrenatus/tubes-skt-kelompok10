"""Uji jaringan putus untuk aturan Hasil Tersegel, dijalankan di Laptop A.

Alur: buka pemungutan, 5 suara tersetor, `tailscale down`, 5 suara ditampung
TPS, panitia menekan Tutup di Laptop B selama jaringan putus, `tailscale up`,
lalu menunggu antrean tersetor dan segel terbuka. Mencetak baris `nama=nilai`
dengan jam, dan ringkasan `lulus=N/M`. Keluar 0 bila semua lulus.

Pemakaian (Laptop A, PowerShell sebagai pengguna yang boleh menjalankan tailscale):
    python tests/uji_partisi_segel.py --cloud http://<IP Laptop B>:9090 [--putus 60]

Pemilih yang dipakai: TI101-TI110 (belum dipakai tests/smoke.py).
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

hasil = []


def jam():
    return time.strftime("%H:%M:%S")


def ambil(metode, url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 method=metode, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode())
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        return {"galat": type(e).__name__}


def cek(nama, nilai, harapan):
    lulus = nilai == harapan
    hasil.append(lulus)
    print(f"[{jam()}] {nama}={nilai} harapan={harapan} {'OK' if lulus else 'GAGAL'}", flush=True)


def catat(nama, nilai):
    print(f"[{jam()}] {nama}={nilai}", flush=True)


def tunggu(fungsi, batas_s):
    akhir = time.time() + batas_s
    while time.time() < akhir:
        if fungsi():
            return True
        time.sleep(1)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--edge", default="http://127.0.0.1:8080")
    ap.add_argument("--cloud", required=True)
    ap.add_argument("--putus", type=int, default=60, help="lama jaringan putus (detik)")
    ap.add_argument("--mulai", type=int, default=101, help="nomor pemilih pertama (10 pemilih dipakai)")
    a = ap.parse_args()
    edge, cloud = a.edge.rstrip("/"), a.cloud.rstrip("/")

    def status():
        return ambil("GET", f"{edge}/status")

    def rekap():
        return ambil("GET", f"{cloud}/rekap")

    def pilih(pid, k):
        return ambil("POST", f"{edge}/suara", {"pemilih_id": pid, "pilihan": k})

    # tahap 1: normal
    ambil("POST", f"{cloud}/pemungutan/buka")
    cek("T1 tps_buka", tunggu(lambda: status().get("pemungutan") == "buka", 30), True)
    m = a.mulai
    for n in range(m, m + 5):
        pilih(f"TI{n:03d}", (n % 4) + 1)
    cek("T1 antre_kosong", tunggu(lambda: status().get("antre") == 0, 30), True)
    st, rk = status(), rekap()
    catat("T1 tps", json.dumps({k: st.get(k) for k in ("diterima", "antre", "terkirim")}))
    catat("T1 pusat_total_suara", rk.get("total_suara"))
    cek("T1 segel", rk.get("segel"), True)
    total_awal = rk.get("total_suara")

    # tahap 2: jaringan putus
    catat("T2 putus_mulai", jam())
    subprocess.run(["tailscale", "down"], check=False)
    time.sleep(3)
    catat("T2 pusat_terjangkau", "galat" not in rekap())
    diterima = sum(1 for n in range(m + 5, m + 10) if pilih(f"TI{n:03d}", (n % 4) + 1).get("diterima"))
    cek("T2 suara_diterima_saat_putus", diterima, 5)
    time.sleep(5)
    st = status()
    cek("T2 antre_saat_putus", st.get("antre"), 5)
    print(f"[{jam()}] >>> PANITIA: tekan TUTUP di Papan Hasil Laptop B SEKARANG, lalu screenshot papan. "
          f"Jaringan dipulihkan {a.putus} detik lagi.", flush=True)
    time.sleep(a.putus)

    # tahap 3: pulih
    subprocess.run(["tailscale", "up"], check=False)
    catat("T3 putus_selesai", jam())
    tunggu(lambda: "galat" not in rekap(), 60)
    rk = rekap()
    catat("T3 pusat_pemungutan", rk.get("pemungutan"))
    catat("T3 alasan_segel_segera_setelah_pulih", rk.get("alasan_segel"))
    cek("T3 tps_terima_tutup", tunggu(lambda: status().get("pemungutan") == "tutup", 60), True)
    cek("T3 antre_kosong", tunggu(lambda: status().get("antre") == 0, 60), True)
    cek("T3 segel_terbuka", tunggu(lambda: rekap().get("segel") is False, 60), True)
    st, rk = status(), rekap()
    catat("T3 tps", json.dumps({k: st.get(k) for k in ("diterima", "antre", "terkirim")}))
    # 5 suara yang ditampung TPS saat putus harus sampai di pusat, tidak hilang
    cek("T3 pusat_total_naik", (rk.get("total_suara") or 0) - (total_awal or 0), 5)
    cek("T3 kiriman_ganda", rk.get("kiriman_ganda"), 0)
    cek("T3 pemilih_ganda", rk.get("pemilih_ganda"), 0)
    catat("T3 per_kandidat", json.dumps(rk.get("per_kandidat"), sort_keys=True))
    print(f"lulus={sum(hasil)}/{len(hasil)}")
    return 0 if all(hasil) else 1


if __name__ == "__main__":
    sys.exit(main())
