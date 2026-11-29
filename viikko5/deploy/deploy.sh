#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/week5"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

sudo rsync -av --delete \
  --exclude="venv/" \
  --exclude="__pycache__/" \
  --exclude=".pytest_cache/" \
  --exclude=".env" \
  "$SRC_DIR/" "$APP_DIR/"

sudo chown -R week5:week5 "$APP_DIR"

if [ -f "$APP_DIR/requirements.txt" ]; then
  sudo -u week5 "$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"
fi

if [ -f "$APP_DIR/deploy/week5.service" ] && [ ! -f /etc/systemd/system/week5.service ]; then
  sudo cp "$APP_DIR/deploy/week5.service" /etc/systemd/system/week5.service
  sudo systemctl daemon-reload
fi

sudo systemctl restart week5
sudo systemctl status week5 --no-pager -l