import glob, json, re, statistics as st
from pathlib import Path

B = (Path(__file__).resolve().parents[1] / "bukti-uji").as_posix() + "/"
hasil = {}
for f in sorted(glob.glob(B + "uji1laptop-U3-s*-*.log")):
    t = open(f, encoding="utf-8").read()
    kunci = re.search(r"U3-(s\w+)-(\d)\.log", f.replace("\\", "/"))
    r = {
        "ulangan": int(kunci.group(2)),
        "waktu_total_s": float(re.search(r"pusat dalam\s*:\s*([\d.]+)", t).group(1)),
        "throughput": float(re.search(r"Throughput sampai pusat\s*:\s*([\d.]+)", t).group(1)),
        "laju_terima": float(re.search(r"Laju terima di TPS\s*:\s*([\d.]+)", t).group(1)),
        "p50": float(re.search(r"p50 ([\d.]+)", t).group(1)),
        "p95": float(re.search(r"p95 ([\d.]+)", t).group(1)),
        "maks": float(re.search(r"maks ([\d.]+)", t).group(1)),
        "ditolak": int(re.search(r"Ditolak di TPS\s*:\s*(\d+)", t).group(1)),
        "disetor": int(re.search(r"Disetor ke pusat rekap\s*:\s*(\d+)", t).group(1)),
    }
    rk = json.loads(re.search(r"# rekap pusat: (.*)", t).group(1))
    r.update(total_pusat=rk["total_suara"], kiriman_ganda=rk["kiriman_ganda"], pemilih_ganda=rk["pemilih_ganda"])
    hasil.setdefault(kunci.group(1), []).append(r)
for k, v in hasil.items():
    rata = {m: round(st.mean(x[m] for x in v), 2) for m in ("waktu_total_s", "throughput", "p50", "p95", "maks")}
    print(k, rata)
    for x in v:
        print("  ", x)
    hasil[k] = {"ulangan": v, "rata_rata": rata}
json.dump(hasil, open(B + "uji1laptop-U3-ringkasan.json", "w", encoding="utf-8"), indent=1)
