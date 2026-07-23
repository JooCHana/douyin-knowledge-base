#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
test -f config.yaml || cp config.example.yaml config.yaml
.venv/bin/python -m douyin_kb run

