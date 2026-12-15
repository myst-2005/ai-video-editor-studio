# MYST Edge - AI video pipeline installer for Windows
# Installs: Node.js LTS (22+), Python 3.12, FFmpeg, yt-dlp, Whisper, HyperFrames (+ agent skills)
# Writes a version report to setup\versions.txt
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
$Log  = Join-Path $PSScriptRoot "versions.txt"

function Refresh-Path {
  $m = [Environment]::GetEnvironmentVariable("Path","Machine")
  $u = [Environment]::GetEnvironmentVariable("Path","User")
  $env:Path = "$m;$u"
}
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Step($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }

if (-not (Have winget)) {
  Write-Host "winget not found. Install 'App Installer' from the Microsoft Store, then run this again." -ForegroundColor Red
  Read-Host "Press Enter to exit"; exit 1
}
$wg = @("--accept-source-agreements","--accept-package-agreements","--silent","-e")

Step "Node.js LTS (Windows may ask for admin approval)"
$nodeOk = $false
if (Have node) { $v = (node -v) -replace 'v',''; if ([int]($v.Split('.')[0]) -ge 22) { $nodeOk = $true } }
if (-not $nodeOk) { winget install --id OpenJS.NodeJS.LTS @wg; Refresh-Path } else { Write-Host "Node $(node -v) already OK" }

Step "Python 3.12"
if (-not (Have py) -and -not (Have python)) { winget install --id Python.Python.3.12 --scope user @wg; Refresh-Path } else { Write-Host "Python already present" }

Step "FFmpeg"
if (-not (Have ffmpeg)) { winget install --id Gyan.FFmpeg @wg; Refresh-Path } else { Write-Host "FFmpeg already present" }

Step "yt-dlp"
if (-not (Have yt-dlp)) { winget install --id yt-dlp.yt-dlp @wg; Refresh-Path } else { yt-dlp -U }

Step "Whisper (downloads PyTorch, ~250 MB - be patient)"
$py = if (Have py) { "py" } else { "python" }
& $py -m pip install --upgrade pip
& $py -m pip install --upgrade openai-whisper
Refresh-Path

Step "HyperFrames CLI"
npm install -g hyperframes
Refresh-Path
hyperframes telemetry disable
npx --yes hyperframes browser ensure

Step "HyperFrames agent skills (global + this project)"
hyperframes skills update
Push-Location $Root; npx --yes skills add heygen-com/hyperframes --skill hyperframes --skill hyperframes-cli --skill hyperframes-registry --skill media-use; Pop-Location

Step "Version check"
$whisperExe = (Get-Command whisper -ErrorAction SilentlyContinue)
$report = @(
  "Checked: $(Get-Date)"
  "Node.js     : $(node -v 2>&1)"
  "npm         : $(npm -v 2>&1)"
  "Python      : $(& $py --version 2>&1)"
  "FFmpeg      : $((ffmpeg -version 2>&1 | Select-Object -First 1))"
  "yt-dlp      : $(yt-dlp --version 2>&1)"
  "Whisper     : $(& $py -c "import importlib.metadata as m; print(m.version('openai-whisper'))" 2>&1)$(if (-not $whisperExe) {'  (whisper.exe not on PATH yet - reopen terminal)'})"
  "PyTorch     : $(& $py -c "import torch; print(torch.__version__)" 2>&1)"
  "HyperFrames : $(hyperframes --version 2>&1)"
)
$report | Tee-Object -FilePath $Log
Write-Host "`nHyperFrames doctor:" -ForegroundColor Cyan
hyperframes doctor 2>&1 | Tee-Object -FilePath $Log -Append
Write-Host "`nDone. Report saved to $Log" -ForegroundColor Green
Read-Host "Press Enter to close"
