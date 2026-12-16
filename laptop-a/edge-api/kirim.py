import logging
import os

import httpx

import lamport as clock

CLOUD_HOST = os.environ["CLOUD_HOST"]
TIMEOUT_S = float(os.getenv("TIMEOUT_S", "1"))
MAKS_COBA = int(os.getenv("MAKS_COBA", "3"))
TPS_TOKEN = os.getenv("TPS_TOKEN", "")
TPS_ID = os.getenv("TPS_ID", "tps-1")
log = logging.getLogger("uvicorn.error")


def kirim_rest(pesan):
    url = f"http://{CLOUD_HOST}:9090/suara"
    seq = pesan["seq"]
    for coba in range(1, MAKS_COBA + 1):
        # aturan 2: nilai clock dititipkan di pesan
        pesan["lamport"] = clock.kirim("kirim", ke="cloud-api", seq=seq, coba=coba)
        try:
            # [FITUR 2] kirim token TPS sebagai header X-TPS-Token
            r = httpx.post(url, json=pesan, headers={"X-TPS-Token": TPS_TOKEN}, timeout=TIMEOUT_S)
            if r.status_code == 201:
                # aturan 3: balasan dari cloud-api diterima
                clock.terima(r.json().get("lamport", 0), "terima-balasan",
                             dari="cloud-api", seq=seq, coba=coba)
            log.info("SETOR seq=%s coba=%s -> %s %s",
                     seq, coba, r.status_code, r.text)
            return {"terkirim": r.status_code == 201, "coba": coba}
        except httpx.TimeoutException:
            clock.lokal("timeout", seq=seq, coba=coba)
            log.warning("SETOR seq=%s coba=%s -> timeout, kirim ulang",
                        seq, coba)
        except httpx.TransportError as e:
            # pusat rekap tidak terjangkau: tidak ada gunanya langsung mencoba lagi
            log.warning("SETOR seq=%s coba=%s -> gagal terhubung (%s)",
                        seq, coba, type(e).__name__)
            break
    return {"terkirim": False, "coba": coba}


def lapor_antrean(hitungan):
    # [ATURAN UNIK] TPS melapor sisa antreannya ke pusat setiap putaran penyetor.
    # Pusat baru membuka segel hasil bila laporan sesudah penutupan berisi antre = 0.
    url = f"http://{CLOUD_HOST}:9090/laporan-tps"
    laporan = {"tps_id": TPS_ID, "antre": hitungan["antre"], "diterima": hitungan["diterima"]}
    try:
        r = httpx.post(url, json=laporan, headers={"X-TPS-Token": TPS_TOKEN}, timeout=TIMEOUT_S)
        return r.status_code == 200
    except httpx.HTTPError:
        return False  # pusat tidak terjangkau; laporan diulang pada putaran berikutnya
