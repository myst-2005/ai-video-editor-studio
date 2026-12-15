@echo off
setlocal
cd /d "%~dp0..\Raw footage"
if not exist transcripts_en mkdir transcripts_en
echo Translating Malayalam speech to English with Whisper MEDIUM (word timings).
echo First run downloads the 1.5 GB model. Expect about 15-20 minutes in total.
for %%F in (*.MOV *.mov *.MP4 *.mp4) do (
  if not exist "transcripts_en\%%~nF.json" (
    echo.
    echo === %%F ===
    whisper "%%F" --model medium --language ml --task translate --word_timestamps True --output_format json --output_dir transcripts_en --fp16 False --condition_on_previous_text False --initial_prompt "AI tools, employees, company, productivity, consulting, outsourced their thinking, de-skilling, research, guardrails, use AI wisely."
  )
)
echo.
dir /b transcripts_en
echo.
echo Done. Tell Claude the English transcripts are ready.
pause
