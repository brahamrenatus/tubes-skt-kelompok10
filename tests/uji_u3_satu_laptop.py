"""U3 satu laptop: edge-api + cloud-api + mosquitto di Docker lokal, tunda 58 ms (tc netem)
pada arah keluar cloud-api, pusat bersih tiap ulangan. Alat ukur = ukur_voting.py (sama dengan U3 dua laptop).
Pemakaian: python tests/uji_u3_satu_laptop.py <label> <setor_tiap_s> <ulangan_mulai> <ulangan_akhir>"""
import json, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1].as_posix()
BUKTI = ROOT + "/bukti-uji"
S05 = "tests/compose.setor05.yml"
label, tiap, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])


def run(*cmd, **kw):
    return subprocess.run(list(cmd), cwd=ROOT, check=True, capture_output=True, text=True, **kw)


def http(method, url):
    req = urllib.request.Request(url, method=method, data=b"" if method == "POST" else None)
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())


def tunggu(fn, batas=90):
    t0 = time.time()
    while time.time() - t0 < batas:
        try:
            if fn():
                return
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit("timeout menunggu layanan")


for n in range(a, b + 1):
    pc, pe = f"tubes-u3c-{label}-{n}", f"tubes-u3e-{label}-{n}"
    cloud = ["docker", "compose", "-p", pc, "-f", "laptop-b/docker-compose.yml", "-f", "tests/compose.cloud-lokal.yml"]
    edge = ["docker", "compose", "-p", pe, "-f", "laptop-a/docker-compose.yml", "-f", "tests/compose.edge-lokal.yml"]
    if tiap != "2":
        edge += ["-f", S05]
    run(*cloud, "up", "-d", "--build")
    tunggu(lambda: http("GET", "http://localhost:9090/rekap"))
    kc = f"{pc}-cloud-api-1"
    run("docker", "run", "--rm", "--net", f"container:{kc}", "--cap-add", "NET_ADMIN", "k3-netem",
        "tc", "qdisc", "add", "dev", "eth0", "root", "netem", "delay", "58ms")
    qd = run("docker", "run", "--rm", "--net", f"container:{kc}", "--cap-add", "NET_ADMIN", "k3-netem",
             "tc", "qdisc", "show", "dev", "eth0").stdout.strip()
    run(*edge, "up", "-d", "--build", "edge-api")
    tunggu(lambda: http("GET", "http://localhost:8080/status"))
    http("POST", "http://localhost:9090/pemungutan/buka")
    tunggu(lambda: http("GET", "http://localhost:8080/status")["pemungutan"] == "buka")
    env = run(*edge, "exec", "-T", "edge-api", "sh", "-c", "echo SETOR_TIAP_S=$SETOR_TIAP_S SETOR_MAKS=$SETOR_MAKS").stdout.strip()
    waktu = time.strftime("%Y-%m-%d %H:%M:%S")
    out = run(*edge, "exec", "-T", "edge-api", "python", "ukur_voting.py", "beban", "150").stdout
    rekap = http("GET", "http://localhost:9090/rekap")
    with open(f"{BUKTI}/uji1laptop-U3-{label}-{n}.log", "w", encoding="utf-8") as f:
        f.write(f"# U3 satu laptop, ulangan {n}, {waktu}\n# proyek {pc} + {pe} (pusat dan TPS baru)\n"
                f"# {env}\n# netem cloud-api eth0: {qd}\n{out}# rekap pusat: {json.dumps(rekap)}\n")
    print(n, out.replace("\n", " | "))
    run(*edge, "stop")
    run(*cloud, "stop")
