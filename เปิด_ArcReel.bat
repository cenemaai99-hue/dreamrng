@echo off
chcp 65001 >nul
rem เปิด ArcReel แบบไม่ใช้ Docker  ->  http://127.0.0.1:1241
rem Python env และ Node 26 อยู่ที่ %USERPROFILE%\.arcreel (นอก OneDrive จะได้ไม่ sync)
set "TOOLS=%USERPROFILE%\.arcreel"
set "PATH=%TOOLS%\node;%TOOLS%\venv\Scripts;%PATH%"
set "UV_PROJECT_ENVIRONMENT=%TOOLS%\venv"
rem ArcReel ไม่ยอมเปิดถ้ามี key ผู้ให้บริการอยู่ใน env (key ต้องใส่ในหน้าเว็บ)
set "ANTHROPIC_API_KEY="
set "OPENAI_API_KEY="
set "GEMINI_API_KEY="
set "GOOGLE_APPLICATION_CREDENTIALS="
cd /d "%~dp0ArcReel"
start "" cmd /c "timeout /t 6 >nul & start http://127.0.0.1:1241"
"%TOOLS%\venv\Scripts\python.exe" -m uvicorn server.app:app --host 127.0.0.1 --port 1241 --timeout-graceful-shutdown 10
pause
