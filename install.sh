#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium
cp -n config.example.yaml config.yaml || true
echo "安装完成：将 cookies.txt 放入当前目录后运行 ./start.sh"

