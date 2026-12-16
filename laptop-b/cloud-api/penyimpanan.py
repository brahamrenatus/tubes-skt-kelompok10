import os
import random
import sqlite3
import threading
import time

DB_PATH = os.getenv("DB_PATH", "/data/pusat.db")
IDEMPOTEN = os.getenv("IDEMPOTEN", "1") == "1"
LAMBAT_PERSEN = int(os.getenv("LAMBAT_PERSEN", "0"))
LAMBAT_MS = int(os.getenv("LAMBAT_MS", "1500"))
DAFTAR_TPS = [t.strip() for t in os.getenv("DAFTAR_TPS", "tps-1").split(",") if t.strip()]
JUMLAH_PEMILIH = 150  # jumlah pemilih terdaftar di TPS, dipakai Paket C

_kunci = threading.Lock()
_db = sqlite3.connect(DB_PATH, check_same_thread=False)
_db.row_factory = sqlite3.Row
_db.execute("""
    CREATE TABLE IF NOT EXISTS suara (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        request_id TEXT,
        tps_id     TEXT,
        seq        INTEGER,
        pemilih_id TEXT,
        pilihan    INTEGER,
        waktu      INTEGER
    )""")
_db.execute("CREATE TABLE IF NOT EXISTS pengaturan (kunci TEXT PRIMARY KEY, nilai TEXT)")
_db.execute("""
    CREATE TABLE IF NOT EXISTS laporan_tps (
        tps_id   TEXT PRIMARY KEY,
        antre    INTEGER,
        diterima INTEGER,
        waktu    INTEGER   -- waktu laporan diterima pusat (ms, jam pusat)
    )""")


def simpan(s):
    duplikat = False
    with _kunci:
        if IDEMPOTEN:
            sudah_ada = _db.execute(
                "SELECT 1 FROM suara WHERE request_id = ?",
                (s["request_id"],)).fetchone()
            duplikat = sudah_ada is not None
        if not duplikat:
            _db.execute(
                "INSERT INTO suara"
                " (request_id, tps_id, seq, pemilih_id, pilihan, waktu)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (s["request_id"], s["tps_id"], s["seq"],
                 s["pemilih_id"], s["pilihan"], s["waktu"]))
            _db.commit()
    # simulasi pusat rekap sibuk: suara SUDAH tersimpan, tetapi balasannya terlambat
    if random.randint(1, 100) <= LAMBAT_PERSEN:
        time.sleep(LAMBAT_MS / 1000)
    return {"tersimpan": not duplikat, "duplikat": duplikat}


def catatan(per_kandidat, pemilih):
    # [FITUR 3] satu kalimat tambahan untuk papan hasil, sesuai paket kelompok.
    # per_kandidat: nomor kandidat -> jumlah suara, misalnya {1: 12, 2: 9}
    # pemilih: jumlah pemilih yang sudah memilih
    if not per_kandidat:
        return "Belum ada suara."
    # Susun persentase suara tiap kandidat (1 angka di belakang koma), dipisah | (Paket A)
    total = sum(per_kandidat.values())
    if not total:
        return "Belum ada suara."
    return " | ".join(
        f"Kandidat {k}: {n / total * 100:.1f}%"
        for k, n in sorted(per_kandidat.items())
    )


def simpan_laporan(tps_id, antre, diterima):
    with _kunci:
        _db.execute("INSERT OR REPLACE INTO laporan_tps VALUES (?, ?, ?, ?)",
                    (tps_id, antre, diterima, int(time.time() * 1000)))
        _db.commit()


def _alasan_segel():
    # [ATURAN UNIK: HASIL TERSEGEL] hasil per kandidat baru dibuka bila
    # (1) pemungutan sudah ditutup, dan (2) setiap TPS di DAFTAR_TPS mengirim
    # laporan SESUDAH penutupan dengan antre = 0, artinya tidak ada suara
    # yang masih tertahan di TPS (mis. karena jaringan sempat putus).
    # Mengembalikan None bila segel boleh dibuka, atau alasan segel.
    baris = _db.execute("SELECT kunci, nilai FROM pengaturan").fetchall()
    atur = {b["kunci"]: b["nilai"] for b in baris}
    if atur.get("pemungutan") != "tutup":
        return "pemungutan belum ditutup"
    waktu_tutup = int(atur.get("waktu_tutup", "0"))
    laporan = {b["tps_id"]: b for b in _db.execute("SELECT * FROM laporan_tps").fetchall()}
    menunggu = []
    for tps in DAFTAR_TPS:
        lap = laporan.get(tps)
        if lap is None or lap["waktu"] < waktu_tutup:
            menunggu.append(f"{tps} belum melapor sesudah penutupan")
        elif lap["antre"] > 0:
            menunggu.append(f"{tps} masih menahan {lap['antre']} suara")
    return "menunggu " + "; ".join(menunggu) if menunggu else None


def tersegel():
    with _kunci:
        return _alasan_segel() is not None


def rekap():
    with _kunci:
        alasan_segel = _alasan_segel()
        laporan = [dict(b) for b in _db.execute(
            "SELECT * FROM laporan_tps ORDER BY tps_id").fetchall()]
        total, kiriman, pemilih = _db.execute(
            "SELECT COUNT(*), COUNT(DISTINCT request_id), COUNT(DISTINCT pemilih_id)"
            " FROM suara").fetchone()
        per_kandidat = _db.execute(
            "SELECT pilihan, COUNT(*) FROM suara"
            " GROUP BY pilihan ORDER BY pilihan").fetchall()
        per_tps = _db.execute(
            "SELECT tps_id, COUNT(*) FROM suara"
            " GROUP BY tps_id ORDER BY tps_id").fetchall()
    if alasan_segel:
        # hanya jumlah total yang terlihat; perolehan tiap kandidat disegel
        per_kandidat = []
    return {
        "segel": alasan_segel is not None,
        "alasan_segel": alasan_segel,
        "laporan_tps": laporan,
        "total_suara": total,
        "kiriman_ganda": total - kiriman,    # suara yang sama tersimpan berulang
        "pemilih_ganda": kiriman - pemilih,  # pemilih yang sama memilih berulang
        "per_kandidat": {str(k): n for k, n in per_kandidat},
        "per_tps": {t: n for t, n in per_tps},
        "catatan": (f"Hasil tersegel: {alasan_segel}." if alasan_segel
                    else catatan({k: n for k, n in per_kandidat}, pemilih)),
    }


def ambil(terakhir=10):
    with _kunci:
        baris = _db.execute(
            "SELECT * FROM suara ORDER BY id DESC LIMIT ?", (terakhir,)).fetchall()
    return [dict(b) for b in baris]


def status():
    with _kunci:
        baris = _db.execute(
            "SELECT nilai FROM pengaturan WHERE kunci = 'pemungutan'").fetchone()
    return baris["nilai"] if baris else "belum dibuka"


def ubah_status(nilai):
    with _kunci:
        _db.execute("INSERT OR REPLACE INTO pengaturan VALUES ('pemungutan', ?)", (nilai,))
        if nilai == "tutup":
            # waktu penutupan menurut jam pusat: laporan TPS sebelum ini tidak dihitung
            _db.execute("INSERT OR REPLACE INTO pengaturan VALUES ('waktu_tutup', ?)",
                        (str(int(time.time() * 1000)),))
        _db.commit()
