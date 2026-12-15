@echo off
setlocal
echo === MCP for Blender setup ===
where winget >nul 2>nul || (echo winget not found. Install "App Installer" from the Microsoft Store first. & pause & exit /b 1)

echo.
echo [1/3] Blender (skipped if already installed)...
winget list --id BlenderFoundation.Blender -e >nul 2>nul || winget install --id BlenderFoundation.Blender -e --accept-source-agreements --accept-package-agreements

echo.
echo [2/3] uv (Python tool runner)...
where uv >nul 2>nul || winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements
set "PATH=%PATH%;%USERPROFILE%\.local\bin;%LOCALAPPDATA%\Microsoft\WinGet\Links"

echo.
echo [3/3] Connecting Blender to your AI apps.
echo When it asks which apps to set up, choose CLAUDE DESKTOP.
uvx mcp-for-blender setup

echo.
echo Done. Now:
echo   1. Fully quit Claude (right-click its tray icon ^> Quit) and reopen it.
echo   2. Open Blender. Press N in the 3D view ^> "MCP for Blender" tab ^> make sure the server is running.
echo   3. Tell Claude "Blender is ready".
pause
