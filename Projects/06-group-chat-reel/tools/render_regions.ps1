$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$names = @{ uae = "MYST_GroupChat_UAE_45s.mp4"; uk = "MYST_GroupChat_UK_45s.mp4"; us = "MYST_GroupChat_US_45s.mp4" }
foreach ($r in "uae", "uk", "us") {
  python -I tools/build.py $r | Select-Object -Last 1
  python -I tools/mix.py $r
  npx hyperframes render . -o ("renders/" + $names[$r]) --video-bitrate 18M 2>&1 | Select-String "MB|rendered|error|Error"
}
python -I tools/build.py master | Select-Object -Last 1
Write-Output "ALL DONE"
