# [폐기 2026-11-26 사용자] 두 계정의 Claude 앱이 각자 작업하는 방식으로 바뀌었다(handoff/두계정_운영.md). 실수로 켜도 돌지 않게 바로 끝낸다.
Write-Host "자동실행기는 폐기되었습니다(2026-11-26). handoff\두계정_운영.md 를 보세요."; exit 0
# 베어타이쿤 CLI 자동 실행기 — 이 창을 열어 두면 큐 폴더의 작업을 순서대로 처리한다.
# 실행 계정: Max 계정(설정 폴더 ~/.claude-max, 처음 한 번 Max계정\claude-max.ps1 에서 /login), 모델 Opus 고정.
# 허용 동작:
#   큐\<id>__cli.txt       : 내용을 프롬프트로 새 CLI 세션 실행
#   큐\<id>__cli-cont.txt  : 이전 CLI 세션을 이어서 실행. 첫 줄이 "resume: <세션ID>"면 그 세션,
#                            없으면 가장 최근에 기록된 세션(로그\<id>.session)
#   큐\<id>__반영.txt      : 승인\승인_리전.txt 의 리전만 원본에 반영 (반영.ps1)
# 사용량 한도에 걸리면: 같은 세션을 잇는 "<id>_재개__cli-cont.txt"를 큐에 넣고, 풀리는 시각까지 기다린 뒤 이어 간다.
# 그 밖의 파일은 무시한다. 종료: 이 창에서 Ctrl+C
$ErrorActionPreference = "Continue"
$ws = "C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장"
Set-Location $ws
foreach ($d in "큐","로그","완료") { New-Item -ItemType Directory -Force "$ws\$d" | Out-Null }
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
[Console]::OutputEncoding = $OutputEncoding
# Max 계정 설정 폴더 사용 + 링크 점검
. "$ws\Max계정\공통.ps1"   # CLAUDE_CONFIG_DIR, 장기 토큰(있으면), Get-MaxLoginState
& powershell -NoProfile -ExecutionPolicy Bypass -File "$ws\Max계정\설치_링크.ps1" | Where-Object { $_ -match "^만듦|^건너뜀" }
# 이 PC의 CLI 셸은 PowerShell이므로 PowerShell(...) 규칙이 실제로 적용된다. Bash(...)는 Git Bash 환경 대비용.
# 파일 복사·삭제 cmdlet(Copy-Item/Remove-Item)은 넣지 않는다: 읽기 전용 원본도 -Force로 덮어쓸 수 있기 때문. 복사는 파이썬으로 한다.
$allowed = @("Read","Edit","Write","Glob","Grep","TodoWrite",
  "PowerShell(python:*)","PowerShell(py:*)","PowerShell(python3:*)",
  "PowerShell(Get-ChildItem:*)","PowerShell(Get-Content:*)","PowerShell(Get-Item:*)","PowerShell(Test-Path:*)","PowerShell(New-Item -ItemType Directory:*)",
  "Bash(python:*)","Bash(py:*)","Bash(python3:*)","Bash(ls:*)","Bash(mkdir:*)")
$flags = @("-p","--model","opus","--permission-mode","acceptEdits","--verbose","--output-format","stream-json","--allowedTools") + $allowed
# 사전 점검: 파이썬·numpy·Pillow가 없으면 CLI를 띄우지 않는다
function Test-Python {
  & python -c "import numpy, PIL" 2>$null
  return ($LASTEXITCODE -eq 0)
}
function Test-Login { return (Get-MaxLoginState).ok }
# 로그에서 세션 ID를 찾아 로그\<id>.session 에 남긴다
function Save-Session($log, $id) {
  if (-not (Test-Path $log)) { return }
  $m = Select-String -Path $log -Pattern '"session_id":"([0-9a-f-]{36})"' -List
  if ($m) { $m.Matches[0].Groups[1].Value | Set-Content "$ws\로그\$id.session" -Encoding ASCII }
}
# 로그 끝의 한도 메시지를 찾아 풀리는 시각을 돌려준다. 한도가 아니면 $null.
function Get-LimitReset($log) {
  if (-not (Test-Path $log)) { return $null }
  $tail = Get-Content $log -Tail 40 -Encoding UTF8
  # 한도 메시지는 CLI가 만든 가짜 답(<synthetic>) 또는 마지막 result 줄에만 있다. 작업 내용 속 "limit" 글자는 무시.
  $hit = $tail | Where-Object { ($_ -match '"type":"result"' -or $_ -match '<synthetic>') -and $_ -match "hit your [^""]*limit|usage limit|""error"":""rate_limit""" } | Select-Object -Last 1
  if (-not $hit) { return $null }
  $now = Get-Date
  if ($hit -match "resets (?:([A-Z][a-z]{2}) (\d{1,2}), )?(\d{1,2})(?::(\d{2}))?\s*(am|pm)") {
    $h = [int]$Matches[3] % 12; if ($Matches[5] -eq "pm") { $h += 12 }
    $mi = if ($Matches[4]) { [int]$Matches[4] } else { 0 }
    if ($Matches[1]) {
      $t = [datetime]::ParseExact("$($Matches[1]) $($Matches[2]) $($now.Year)", "MMM d yyyy", [Globalization.CultureInfo]::InvariantCulture).AddHours($h).AddMinutes($mi)
      if ($t -lt $now.AddDays(-1)) { $t = $t.AddYears(1) }
    } else {
      $t = $now.Date.AddHours($h).AddMinutes($mi); if ($t -le $now) { $t = $t.AddDays(1) }
    }
    return $t.AddMinutes(2)
  }
  return $now.AddMinutes(30)   # 시각을 못 읽으면 30분 뒤 다시 시도
}
function Get-LastSession {
  $f = Get-ChildItem "$ws\로그" -Filter "*.session" -File | Sort-Object LastWriteTime | Select-Object -Last 1
  if ($f) { return (Get-Content $f.FullName -Raw).Trim() } else { return $null }
}
# 진행 보기 창(진행률·예상 종료·최근 동작)을 함께 띄운다. 이미 떠 있으면 그대로 둔다.
if (-not (Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -eq "베어타이쿤 자동실행기 진행" })) {
  Start-Process powershell -ArgumentList @("-NoProfile","-ExecutionPolicy","Bypass","-File","`"$ws\Max계정\진행보기.ps1`"") -WorkingDirectory $ws
}
"자동 실행기 시작 $(Get-Date)  (큐: $ws\큐, 계정 폴더: $env:CLAUDE_CONFIG_DIR, 모델: opus, $((Get-MaxLoginState).text))"
while ($true) {
  "대기 중 $(Get-Date -Format 'HH:mm:ss') · Max $((Get-MaxLoginState).text)" | Set-Content "$ws\로그\_상태.txt" -Encoding UTF8
  $job = Get-ChildItem "$ws\큐" -File -Filter "*__*.txt" | Sort-Object Name | Select-Object -First 1
  if (-not $job) { Start-Sleep -Seconds 10; continue }
  $id, $kind = $job.BaseName -split "__", 2
  if ($kind -like "cli*" -and -not (Test-Login)) {
    "로그인 필요: $((Get-MaxLoginState).text) $(Get-Date -Format 'HH:mm:ss')" | Set-Content "$ws\로그\_상태.txt" -Encoding UTF8
    Start-Sleep -Seconds 60; continue
  }
  $log = "$ws\로그\$id.log"
  "실행 중 $id ($kind) $(Get-Date -Format 'HH:mm:ss')" | Set-Content "$ws\로그\_상태.txt" -Encoding UTF8
  "[$(Get-Date -Format 'HH:mm:ss')] $id 시작 ($kind)"
  $code = -1; $sid = $null; if (Test-Path $log) { Remove-Item $log }
  try {
    switch ($kind) {
      "cli" {
        if (-not (Test-Python)) { "사전 점검 실패: python/numpy/Pillow 없음. CLI를 실행하지 않음." | Set-Content $log -Encoding UTF8; $code = 90; break }
        $p = "CLAUDE.md 규칙을 반드시 지켜라.`n`n" + (Get-Content $job.FullName -Raw -Encoding UTF8)
        # stream-json: 진행 중에도 로그에 한 줄씩 쌓인다. 최종 보고는 마지막 "result" 줄.
        $p | & claude @flags 2>&1 | ForEach-Object { Add-Content -Path $log -Value "$_" -Encoding UTF8 }
        $code = $LASTEXITCODE }
      "cli-cont" {
        if (-not (Test-Python)) { "사전 점검 실패: python/numpy/Pillow 없음. CLI를 실행하지 않음." | Set-Content $log -Encoding UTF8; $code = 90; break }
        $p = Get-Content $job.FullName -Raw -Encoding UTF8
        if ($p -match "^\s*resume:\s*([0-9a-f-]{36})") { $sid = $Matches[1]; $p = ($p -replace "^\s*resume:[^\r\n]*\r?\n?", "") }
        else { $sid = Get-LastSession }
        if ($sid) { "이어갈 세션: $sid" | Set-Content $log -Encoding UTF8
          $p | & claude --resume $sid @flags 2>&1 | ForEach-Object { Add-Content -Path $log -Value "$_" -Encoding UTF8 } }
        else { $p | & claude --continue @flags 2>&1 | ForEach-Object { Add-Content -Path $log -Value "$_" -Encoding UTF8 } }
        $code = $LASTEXITCODE }
      "반영" {
        & powershell -ExecutionPolicy Bypass -File "$ws\반영.ps1" *> $log
        $code = $LASTEXITCODE }
      default { "알 수 없는 작업 종류: $kind (무시)" | Set-Content $log -Encoding UTF8 }
    }
  } catch { $_ | Out-String | Add-Content $log -Encoding UTF8 }
  if ($kind -like "cli*") { Save-Session $log $id }
  Move-Item $job.FullName "$ws\완료\$($job.Name)" -Force
  $reset = if ($kind -like "cli*") { Get-LimitReset $log } else { $null }
  if ($reset) {
    $s = if (Test-Path "$ws\로그\$id.session") { (Get-Content "$ws\로그\$id.session" -Raw).Trim() } elseif ($sid) { $sid } else { $null }
    $body = "사용량 한도로 멈췄던 작업을 이어서 진행해. 산출물\*_인계.md가 있으면 먼저 읽고, 원래 지시와 CLAUDE.md 규칙을 그대로 지켜."
    if ($s) { $body = "resume: $s`n$body" }
    [IO.File]::WriteAllText("$ws\큐\${id}_재개__cli-cont.txt", $body, (New-Object Text.UTF8Encoding $false))
    "$id 한도 걸림 → ${id}_재개 큐에 넣음, $($reset.ToString('MM-dd HH:mm'))까지 대기 $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content "$ws\로그\_완료목록.txt" -Encoding UTF8
    "[$(Get-Date -Format 'HH:mm:ss')] $id 한도 걸림, $($reset.ToString('MM-dd HH:mm'))까지 대기"
    while ((Get-Date) -lt $reset) {
      "한도 대기 중 ($($reset.ToString('MM-dd HH:mm'))에 ${id}_재개) $(Get-Date -Format 'HH:mm:ss')" | Set-Content "$ws\로그\_상태.txt" -Encoding UTF8
      Start-Sleep -Seconds 60 }
    continue
  }
  "$id 종료 코드=$code $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content "$ws\로그\_완료목록.txt" -Encoding UTF8
  "[$(Get-Date -Format 'HH:mm:ss')] $id 끝 (코드 $code)"
}
