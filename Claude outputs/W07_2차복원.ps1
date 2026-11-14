# 베어타이쿤 W07 → 2차 완료본으로 되돌린 새 분기 만들기
# 현재 W07은 건드리지 않고, 복사본(통합월드_W07_2차복원)에서만 되돌린다.
# 실행: PowerShell에서  powershell -ExecutionPolicy Bypass -File .\W07_2차복원.ps1

$root   = "$env:USERPROFILE\Desktop\베어타이쿤 월드맵"
$src    = Join-Path $root "통합월드_W07"
$dst    = Join-Path $root "통합월드_W07_2차복원"
$bak    = Join-Path $src  "Backup_02R3_원본"
$cutoff = Get-Date "2026-11-13 16:38:00"

if (Test-Path $dst) { Write-Host "이미 $dst 가 있습니다. 이름을 바꾸거나 지운 뒤 다시 실행하세요."; exit 1 }

Write-Host "1/4 W07 전체 복사 중 (수 분 걸릴 수 있음)..."
Copy-Item $src $dst -Recurse

# 리전 폴더 찾기 (r.*.mca 가 있는 overworld 폴더)
$region = Get-ChildItem (Join-Path $dst "Minecraft") -Recurse -Filter "r.0.0.mca" |
          Select-Object -First 1 | ForEach-Object { $_.DirectoryName }
if (-not $region) { Write-Host "리전 폴더를 찾지 못했습니다."; exit 1 }
Write-Host "리전 폴더: $region"

Write-Host "2/4 백업 리전 덮어쓰기..."
$tmp = Join-Path $env:TEMP "bt_restore"; Remove-Item $tmp -Recurse -ErrorAction SilentlyContinue
New-Item $tmp -ItemType Directory | Out-Null
Expand-Archive (Join-Path $bak "Backup_02R3_원본.zip") $tmp -Force
if (Test-Path (Join-Path $bak "Backup_02R3_추가원본.zip")) { Expand-Archive (Join-Path $bak "Backup_02R3_추가원본.zip") $tmp -Force }
if (Test-Path (Join-Path $bak "r.9.0.mca")) { Copy-Item (Join-Path $bak "r.9.0.mca") $tmp -Force }
$restored = Get-ChildItem $tmp -Recurse -Filter "*.mca"
$restored | ForEach-Object { Copy-Item $_.FullName (Join-Path $region $_.Name) -Force }
Write-Host ("  복원한 리전: " + $restored.Count + "개")

Write-Host "3/4 3차 이후 바뀌었지만 백업에 없는 리전 확인..."
$names = $restored | ForEach-Object { $_.Name }
$other = Get-ChildItem $region -Filter "*.mca" |
         Where-Object { $_.LastWriteTime -gt $cutoff -and $names -notcontains $_.Name }
$report = Join-Path $dst "복원_확인.txt"
"복원 리전 수: $($restored.Count)" | Out-File $report -Encoding utf8
"백업에 없지만 16:38 이후 수정된 리전 (2차 상태로 못 돌아간 곳):" | Out-File $report -Append -Encoding utf8
$other | ForEach-Object { "$($_.Name)  $($_.LastWriteTime)" } | Out-File $report -Append -Encoding utf8
Write-Host ("  해당 리전: " + $other.Count + "개 → " + $report)

Write-Host "4/4 완료. 마인크래프트에서 '통합월드_W07_2차복원\Minecraft\...' 월드를 열어 확인하세요."
