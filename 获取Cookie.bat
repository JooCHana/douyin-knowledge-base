@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo 请先运行 install.bat 安装环境。
  pause
  exit /b 1
)
if not exist "config.yaml" copy /Y "config.example.yaml" "config.yaml" >nul
".venv\Scripts\python.exe" -m douyin_kb login
pause

