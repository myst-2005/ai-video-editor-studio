@echo off
setlocal
cd /d "%~dp0..\Raw footage"
echo Transcribing raw footage with Whisper (word timings). This can take 5-10 minutes...
for %%F in (*.MOV *.mov *.MP4 *.mp4) do (
  if not exist "transcripts\%%~nF.json" (
    echo.
    echo === %%F ===
    whisper "%%F" --model small --word_timestamps True --output_format json --output_dir transcripts --fp16 False --condition_on_previous_text False
  )
)
echo.
dir /b transcripts
echo.
echo Done. Tell Claude the transcripts are ready.
pause
