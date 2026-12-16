# U3 dua laptop, sisi Laptop B (pusat). Dijalankan di folder laptop-b:
#   powershell -ExecutionPolicy Bypass -File .\pusat_u3_dua_laptop.ps1
# Enam putaran (3 x SETOR_TIAP_S=2, lalu 3 x SETOR_TIAP_S=0.5, diatur di Laptop A).
# Tiap putaran memakai proyek compose baru, jadi pusat selalu mulai kosong (tanpa down -v).
# Putaran selesai sendiri setelah pusat menerima 150 suara.
$ErrorActionPreference = "Stop"
function Get-Rekap {
    try { return Invoke-RestMethod -Uri "http://localhost:9090/rekap" -TimeoutSec 3 } catch { return $null }
}
# hentikan kontainer lain yang memakai port 9090 / 1883 (tanpa menghapus data)
foreach ($port in 9090, 1883) {
    $ids = docker ps -q --filter "publish=$port"
    if ($ids) { docker stop $ids | Out-Null }
}
for ($n = 1; $n -le 6; $n++) {
    $proyek = "tubes-u3b-$n"
    Write-Host "== Putaran $n dari 6: menyalakan pusat baru ($proyek)"
    docker compose -p $proyek up -d --build
    while (-not (Get-Rekap)) { Start-Sleep 1 }
    Write-Host "   pusat siap, menunggu 150 suara dari Laptop A..."
    while ($true) {
        $r = Get-Rekap
        if ($r -and $r.total_suara -ge 150) { break }
        Start-Sleep 2
    }
    Write-Host "   150 suara diterima. Memberi waktu Laptop A mencatat hasil..."
    Start-Sleep 25
    docker compose -p $proyek stop
}
Write-Host "== Selesai. Semua putaran sudah dijalankan. Boleh ditutup."
