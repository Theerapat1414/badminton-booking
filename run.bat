@echo off
chcp 65001 >nul
echo กำลังเริ่มต้นระบบจองสนามแบดมินตัน...
if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
    "%LOCALAPPDATA%\Python\bin\python.exe" app.py
) else (
    python app.py
)
pause
