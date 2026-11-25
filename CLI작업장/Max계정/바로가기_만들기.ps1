# 어느 창에서든 Max 계정 CLI를 바로 쓰게: (1) PowerShell 프로필에 claude-max 명령, (2) 바탕화면 바로가기 2개.
# 여러 번 실행해도 된다(이미 있으면 그대로 둠).
$ws = "C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장"
$begin = "# >>> 베어타이쿤 Max 계정 CLI >>>"
$block = @"
$begin
# claude-max : Max 계정(~/.claude-max, Opus)으로 Claude Code 열기. 인자는 그대로 넘김(예: claude-max -c)
function claude-max { & "$ws\Max계정\claude-max.ps1" @args }
# <<< 베어타이쿤 Max 계정 CLI <<<
"@
$docs = [Environment]::GetFolderPath('MyDocuments')
foreach ($p in "$docs\WindowsPowerShell\Microsoft.PowerShell_profile.ps1", "$docs\PowerShell\Microsoft.PowerShell_profile.ps1") {
  New-Item -ItemType Directory -Force (Split-Path $p) | Out-Null
  $cur = if (Test-Path $p) { Get-Content $p -Raw -Encoding UTF8 } else { "" }
  if ($cur -and $cur.Contains($begin)) { "있음  $p"; continue }
  [IO.File]::WriteAllText($p, ($cur + "`r`n" + $block + "`r`n").TrimStart(), (New-Object Text.UTF8Encoding $true))
  "추가  $p"
}
$sh = New-Object -ComObject WScript.Shell
$desk = [Environment]::GetFolderPath('Desktop')
foreach ($s in @(
  @{ n = "Claude Max (베어타이쿤).lnk"; f = "$ws\Max계정\claude-max.ps1"; d = "Max 계정으로 Claude Code 대화형 창 열기(Opus)" },
  @{ n = "베어타이쿤 자동실행기 (Max).lnk"; f = "$ws\자동실행기.ps1"; d = "큐 작업을 Max 계정으로 처리하는 자동 실행기" })) {
  $lnk = $sh.CreateShortcut((Join-Path $desk $s.n))
  $lnk.TargetPath = "$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"
  $lnk.Arguments = "-NoExit -ExecutionPolicy Bypass -File `"$($s.f)`""
  $lnk.WorkingDirectory = Split-Path $ws
  $lnk.Description = $s.d
  $lnk.Save(); "바로가기  $($s.n)"
}
