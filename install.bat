@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m venv .venv
if errorlevel 1 exit /b 1
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo 安装完成。Windows 默认直接使用系统 Microsoft Edge。
echo 请双击 获取Cookie.bat 扫码登录，然后运行 start.bat。
pause
