"""U3 dua laptop, sisi Laptop A (TPS). Pasangan Laptop B: tests/pusat_u3_dua_laptop.ps1.
Urutan putaran harus sama di kedua sisi: s2 ulangan 1-3, lalu s05 ulangan 1-3.
Tiap putaran: tunggu pusat baru (total_suara 0), TPS baru, buka pemungutan, ukur_voting.py beban 150.
Pemakaian: python tests/uji_u3_dua_laptop.py"""
import json, subprocess, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1].as_posix()
BUKTI = ROOT + "/bukti-uji"
PUSAT = "http://100.82.137.41:9090"
TS = "C:/Program Files/Tailscale/tailscale.exe"
PUTARAN = [("s2", "2", n) for n in (1, 2, 3)] + [("s05", "0.5", n) for n in (1, 2, 3)]


def run(*cmd):
    return subprocess.run(list(cmd), cwd=ROOT, check=True, capture_output=True, text=True)


def http(method, url):
    req = urllib.request.Request(url, method=method, data=b"" if method == "POST" else None)
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())


def tunggu(fn, batas, pesan):
    t0 = time.time()
    while time.time() - t0 < batas:
        try:
            if fn():
                return
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit("timeout: " + pesan)


for label, tiap, n in PUTARAN:
    print(f"== {label} ulangan {n}: menunggu pusat baru di Laptop B", flush=True)
    tunggu(lambda: http("GET", PUSAT + "/rekap")["total_suara"] == 0, 900, "pusat baru")
    time.sleep(3)  # beri waktu mosquitto Laptop B siap sebelum Edge menyala (K6)
    ping = subprocess.run([TS, "ping", "-c", "3", "100.82.137.41"], capture_output=True, text=True).stdout.strip()
    pe = f"tubes-u3e2-{label}-{n}"
    edge = ["docker", "compose", "-p", pe, "-f", "laptop-a/docker-compose.yml"]
    if tiap != "2":
        edge += ["-f", "tests/compose.setor05.yml"]
    run(*edge, "up", "-d", "--build", "edge-api")
    tunggu(lambda: http("GET", "http://localhost:8080/status"), 90, "edge-api")
    http("POST", PUSAT + "/pemungutan/buka")
    tunggu(lambda: http("GET", "http://localhost:8080/status")["pemungutan"] == "buka", 60, "pengumuman buka")
    env = run(*edge, "exec", "-T", "edge-api", "sh", "-c",
              "echo CLOUD_HOST=$CLOUD_HOST SETOR_TIAP_S=$SETOR_TIAP_S SETOR_MAKS=$SETOR_MAKS").stdout.strip()
    waktu = time.strftime("%Y-%m-%d %H:%M:%S")
    out = run(*edge, "exec", "-T", "edge-api", "python", "ukur_voting.py", "beban", "150").stdout
    rekap = http("GET", PUSAT + "/rekap")
    with open(f"{BUKTI}/uji2laptop-U3-{label}-{n}.log", "w", encoding="utf-8") as f:
        f.write(f"# U3 dua laptop, {label} ulangan {n}, {waktu}\n"
                f"# TPS {pe} (Laptop A, data baru); pusat Laptop B proyek baru (total_suara awal 0)\n"
                f"# {env}\n" + "".join(f"# {b}\n" for b in ping.splitlines()) +
                f"{out}# rekap pusat: {json.dumps(rekap)}\n")
    print(out.replace("\n", " | "), flush=True)
    run(*edge, "stop")
print("== selesai")
