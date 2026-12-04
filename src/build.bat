@echo off
setlocal enabledelayedexpansion

echo ===================================================
echo   Miomichat Standalone Executable Build Script
echo ===================================================
echo.

:: 1. Check whether Python is installed
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed or not found in system PATH.
    echo Please install Python 3.11 or newer from https://www.python.org/
    exit /b 1
)

echo [OK] Python detected:
python --version

:: 2. Install required dependencies
echo.
echo Installing project dependencies from requirements.txt...
python -m pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install required dependencies.
    exit /b 1
)

:: 3. Install / verify PyInstaller
echo.
echo Checking / installing PyInstaller...
python -m pip install pyinstaller
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install PyInstaller.
    exit /b 1
)

:: 4. Run the build command
echo.
echo Building standalone executable with PyInstaller...
pyinstaller --onefile --console --name miomichat src/main.py
if %ERRORLEVEL% neq 0 (
    echo [ERROR] PyInstaller build failed.
    exit /b 1
)

:: 5. Check whether the executable was successfully generated
if not exist "dist\miomichat.exe" (
    echo [ERROR] dist\miomichat.exe was not found after build.
    exit /b 1
)

:: 6. Display final executable location
echo.
echo ===================================================
echo [SUCCESS] Build completed successfully!
echo Final executable location: dist\miomichat.exe
echo ===================================================
echo.
