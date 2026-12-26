#!/usr/bin/env bash
set -euo pipefail

# One-command setup for 24x7 WorldQuant BRAIN Auto-Researcher on Ubuntu (Oracle Always Free VM)
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$REPO_DIR/local-agent/.env"

echo "=== 1. Installing Python & venv dependencies ==="
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip git

python3 -m venv "$REPO_DIR/.venv"
"$REPO_DIR/.venv/bin/pip" install --upgrade pip
"$REPO_DIR/.venv/bin/pip" install requests openai

if [ ! -f "$ENV_FILE" ]; then
  echo "=== 2. Creating $ENV_FILE ==="
  read -rp "Enter BRAIN_EMAIL: " b_email
  read -rsp "Enter BRAIN_PASSWORD: " b_pass
  echo ""
  cat > "$ENV_FILE" <<EOF
BRAIN_EMAIL=$b_email
BRAIN_PASSWORD=$b_pass
EOF
  chmod 600 "$ENV_FILE"
fi

echo "=== 3. Installing systemd service (brain-researcher) ==="
SERVICE_FILE="/etc/systemd/system/brain-researcher.service"
sudo tee "$SERVICE_FILE" > /dev/null <<EOF
[Unit]
Description=WorldQuant BRAIN 24x7 Auto-Researcher
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$REPO_DIR/local-agent
EnvironmentFile=$ENV_FILE
ExecStart=$REPO_DIR/.venv/bin/python $REPO_DIR/local-agent/auto_researcher_daemon.py --per-target 50 --sleep-seconds 600
Restart=always
RestartSec=60

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable brain-researcher
sudo systemctl restart brain-researcher

echo "=== Done! 24x7 Daemon is RUNNING ==="
echo "Check live logs with: sudo journalctl -u brain-researcher -f"
