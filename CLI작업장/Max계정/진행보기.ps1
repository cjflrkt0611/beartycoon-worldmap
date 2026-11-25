# 자동실행기 진행 보기 창(읽기만 함). 자동실행기와 따로 열어 두면 10초마다 진행률·예상 종료·최근 동작을 보여 준다.
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
[Console]::OutputEncoding = $OutputEncoding
$env:PYTHONIOENCODING = "utf-8"
$Host.UI.RawUI.WindowTitle = "베어타이쿤 자동실행기 진행"
& python -I "$PSScriptRoot\진행보기.py"
