@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo 请先运行 install.bat 安装环境。
  pause
  exit /b 1
)
if not exist "config.yaml" copy /Y "config.example.yaml" "config.yaml" >nul
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
set HF_HUB_DISABLE_TELEMETRY=1
set HF_HUB_VERBOSITY=error
set PYTHONWARNINGS=ignore:pkg_resources is deprecated as an API:UserWarning
".venv\Scripts\python.exe" -m douyin_kb run
pause
