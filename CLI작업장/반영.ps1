# 승인된 리전만 작업장 → 원본으로 반영. 승인\승인_리전.txt 에 r.X.Z.mca 를 한 줄씩.
$ErrorActionPreference = "Stop"
$root = "C:\Users\처리\Desktop\베어타이쿤 월드맵"
$ws   = "$root\CLI작업장"
$reg  = "dimensions\minecraft\overworld\region"
$main = "$root\통합월드_W07\Minecraft\BearTycoon_W07_6000\$reg"
$src  = "$ws\월드\BearTycoon_W07_6000\$reg"
$list = Get-Content "$ws\승인\승인_리전.txt" | Where-Object { $_ -match '^r\.-?\d+\.-?\d+\.mca$' }
if (-not $list) { "승인 리전 없음"; return }
$stamp = Get-Date -Format "yyyyMMdd_HHmm"
$bk = "$root\통합월드_W07\Backup_반영전_$stamp"
New-Item -ItemType Directory -Force $bk | Out-Null
foreach ($n in $list) {
  if (-not (Test-Path "$src\$n")) { throw "작업장에 없음: $n" }
  Copy-Item "$main\$n" "$bk\$n" -ErrorAction SilentlyContinue
  $f = Get-Item "$main\$n" -ErrorAction SilentlyContinue
  if ($f) { $f.IsReadOnly = $false }
  Copy-Item "$src\$n" "$main\$n" -Force
  (Get-Item "$main\$n").IsReadOnly = $true
  "반영: $n"
}
Move-Item "$ws\승인\승인_리전.txt" "$ws\승인\반영완료_$stamp.txt"
"완료. 반영 전 원본 백업: $bk"
