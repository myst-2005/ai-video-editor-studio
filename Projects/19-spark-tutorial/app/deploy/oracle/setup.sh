#!/usr/bin/env bash
# Runs ON the Oracle Cloud server (Ubuntu 22.04/24.04), as root. deploy.sh uploads and starts it.
# Installs Node 22 and Caddy (automatic HTTPS), unpacks the app, and runs it as a system service.
# Safe to run again: every run updates the app to the uploaded version and keeps the quizzes.
#
# Usage: sudo bash setup.sh <hostname> <app.tar.gz> <env-file>
set -euo pipefail

HOSTNAME_ARG="$1"; TARBALL="$2"; ENV_UPLOAD="$3"
APP_DIR=/opt/x-live-quiz
DATA_DIR=/var/lib/x-live-quiz
ENV_FILE=/etc/x-live-quiz.env
SVC=x-live-quiz
export DEBIAN_FRONTEND=noninteractive

step() { echo; echo "==> $*"; }

step "System packages"
apt-get update -qq
apt-get install -y -qq curl ca-certificates gnupg debian-keyring debian-archive-keyring apt-transport-https netfilter-persistent iptables-persistent >/dev/null

if ! command -v node >/dev/null || [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 22 ]; then
  step "Node.js 22 (NodeSource apt repository)"
  install -d -m 0755 /etc/apt/keyrings
  curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor --yes -o /etc/apt/keyrings/nodesource.gpg
  echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" > /etc/apt/sources.list.d/nodesource.list
  apt-get update -qq && apt-get install -y -qq nodejs >/dev/null
fi
echo "node $(node -v)"

if ! command -v caddy >/dev/null; then
  step "Caddy web server (official apt repository)"
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/gpg.key | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -qq && apt-get install -y -qq caddy >/dev/null
fi
echo "caddy $(caddy version | cut -d' ' -f1)"

step "Open ports 80 and 443 in the server firewall"
# Oracle's Ubuntu images reject everything but SSH by default.
for port in 80 443; do
  iptables -C INPUT -p tcp --dport "$port" -m conntrack --ctstate NEW -j ACCEPT 2>/dev/null \
    || iptables -I INPUT 1 -p tcp --dport "$port" -m conntrack --ctstate NEW -j ACCEPT
done
netfilter-persistent save >/dev/null 2>&1 || true

step "App files"
id -u xquiz >/dev/null 2>&1 || useradd --system --home "$APP_DIR" --shell /usr/sbin/nologin xquiz
install -d -o xquiz -g xquiz -m 0750 "$DATA_DIR"
rm -rf "$APP_DIR.new" && mkdir -p "$APP_DIR.new"
tar -xzf "$TARBALL" -C "$APP_DIR.new"
chown -R xquiz:xquiz "$APP_DIR.new"
(cd "$APP_DIR.new" && sudo -u xquiz env npm_config_cache=/tmp/xquiz-npm-cache npm ci --omit=dev --no-audit --no-fund --loglevel=error)
rm -rf /tmp/xquiz-npm-cache
rm -rf "$APP_DIR.old"; [ -d "$APP_DIR" ] && mv "$APP_DIR" "$APP_DIR.old"
mv "$APP_DIR.new" "$APP_DIR"

step "Settings"
install -o root -g xquiz -m 0640 "$ENV_UPLOAD" "$ENV_FILE"
rm -f "$ENV_UPLOAD"

cat > /etc/systemd/system/$SVC.service <<EOF
[Unit]
Description=X by edge live quiz server
After=network-online.target
Wants=network-online.target

[Service]
User=xquiz
WorkingDirectory=$APP_DIR
EnvironmentFile=$ENV_FILE
Environment=NODE_ENV=production HOST=127.0.0.1 PORT=3000 DATA_DIR=$DATA_DIR
ExecStart=/usr/bin/node server.js
Restart=always
RestartSec=3
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$DATA_DIR
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/caddy/Caddyfile <<EOF
$HOSTNAME_ARG {
  encode gzip
  reverse_proxy 127.0.0.1:3000
}
EOF

step "Start"
systemctl daemon-reload
systemctl enable --now $SVC >/dev/null 2>&1
systemctl restart $SVC
systemctl enable caddy >/dev/null 2>&1
systemctl reload caddy 2>/dev/null || systemctl restart caddy

for i in $(seq 1 20); do
  if curl -fs http://127.0.0.1:3000/healthz >/dev/null; then break; fi
  sleep 1
done
curl -fs http://127.0.0.1:3000/healthz && echo || { echo "App did not start:"; journalctl -u $SVC -n 30 --no-pager; exit 1; }
rm -rf "$APP_DIR.old" "$TARBALL"
echo "Done: https://$HOSTNAME_ARG"
