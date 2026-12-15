@echo off
setlocal
cd /d "%~dp0..\Reference"
echo Downloading reference reels into %CD% ...
set LINKS=https://www.instagram.com/p/DfJ52pVzp67/ https://www.instagram.com/p/DfSNyBMzUHs/ https://www.instagram.com/p/De82EmlP5ow/ https://www.instagram.com/p/DfNH94MuR6D/ https://www.instagram.com/p/DfPuiYyP4Hy/
set OUT=-o "ref_%%(id)s.%%(ext)s" -f "bv*+ba/b" --merge-output-format mp4 --write-info-json --no-playlist --ignore-errors

yt-dlp %OUT% %LINKS%

rem If Instagram asked for a login, retry using your browser's Instagram session
for %%L in (DfJ52pVzp67 DfSNyBMzUHs De82EmlP5ow DfNH94MuR6D DfPuiYyP4Hy) do (
  if not exist "ref_%%L.mp4" (
    echo Retrying %%L with your Edge login cookies...
    yt-dlp %OUT% --cookies-from-browser edge "https://www.instagram.com/p/%%L/"
  )
)
for %%L in (DfJ52pVzp67 DfSNyBMzUHs De82EmlP5ow DfNH94MuR6D DfPuiYyP4Hy) do (
  if not exist "ref_%%L.mp4" (
    echo Retrying %%L with your Chrome login cookies - close Chrome first if this fails...
    yt-dlp %OUT% --cookies-from-browser chrome "https://www.instagram.com/p/%%L/"
  )
)

echo.
echo Transcribing speech with word timings (Whisper, small model - first run downloads it)...
for %%F in (ref_*.mp4) do whisper "%%F" --model small --word_timestamps True --output_format json --output_dir . --fp16 False

echo.
dir /b ref_*
echo.
echo Done. Tell Claude the reference reels are ready.
pause
