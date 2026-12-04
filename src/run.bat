@echo off
setlocal

if exist "dist\miomichat.exe" (
    echo Launching compiled executable: dist\miomichat.exe
    "dist\miomichat.exe"
) else (
    echo Compiled executable not found. Running from Python source: src\main.py
    python src\main.py
)
