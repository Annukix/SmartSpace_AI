@echo off
setlocal
cd /d "%~dp0"

echo [1/4] Cleaning old build...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [2/4] Building SmartSpaceAI.exe...
python -m PyInstaller ^
  --noconfirm ^
  --onedir ^
  --windowed ^
  --name "SmartSpaceAI" ^
  --collect-all smartspace_ai ^
  --collect-all llama_cpp ^
  --hidden-import llama_cpp ^
  --add-data "models;models" ^
  launcher.py

if errorlevel 1 (
  echo Failed to build SmartSpaceAI.exe
  pause
  exit /b 1
)

echo [3/4] Building download_model.exe...
python -m PyInstaller ^
  --noconfirm ^
  --onefile ^
  --console ^
  --name "download_model" ^
  download_model.py

if errorlevel 1 (
  echo Failed to build download_model.exe
  pause
  exit /b 1
)

echo [4/4] Done.
echo Main app: dist\SmartSpaceAI\SmartSpaceAI.exe
echo Downloader: dist\download_model.exe
pause
