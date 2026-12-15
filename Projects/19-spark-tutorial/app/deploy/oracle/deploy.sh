#!/usr/bin/env bash
# Runs on YOUR computer (Git Bash). Sends the committed code to the Oracle server and (re)starts it.
#
# First time:  bash deploy/oracle/deploy.sh --ip 1.2.3.4 --key ~/Downloads/ssh-key.key [--host quiz.example.com] [--origin https://x.vercel.app]
# After that:  bash deploy/oracle/deploy.sh          (remembers the settings in deploy/oracle/target.conf)
#
# Settings (GOOGLE_CLIENT_ID, DASHSCOPE_API_KEY, DATABASE_URL) come from the project's .env file and are never printed.
set -euo pipefail
cd "$(dirname "$0")/../.."
CONF=deploy/oracle/target.conf
[ -f "$CONF" ] && . "$CONF"

while [ $# -gt 0 ]; do
  case "$1" in
    --ip) IP="$2"; shift 2 ;;
    --key) KEY="$2"; shift 2 ;;
    --host) HOST_NAME="$2"; shift 2 ;;
    --origin) ORIGIN="${2%/}"; shift 2 ;;
    --user) SSH_USER="$2"; shift 2 ;;
    *) echo "Unknown option $1"; exit 1 ;;
  esac
done
: "${IP:?Give the server address with --ip}"
: "${KEY:?Give the SSH key file with --key}"
SSH_USER="${SSH_USER:-ubuntu}"
HOST_NAME="${HOST_NAME:-${IP//./-}.sslip.io}"   # free name that points at the IP, so HTTPS works without buying a domain
ORIGIN="${ORIGIN:-}"
printf 'IP=%q\nKEY=%q\nHOST_NAME=%q\nORIGIN=%q\nSSH_USER=%q\n' "$IP" "$KEY" "$HOST_NAME" "$ORIGIN" "$SSH_USER" > "$CONF"

if [ -n "$(git status --porcelain -- . ':!deploy/oracle/target.conf')" ]; then
  echo "Note: uncommitted changes are NOT deployed. Only the last commit is sent."
fi

# Server settings: safe values from here, secrets copied from .env without printing them.
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
get() { grep -E "^$1=" .env 2>/dev/null | tail -1 | cut -d= -f2- | tr -d '\r' | sed -E 's/^"(.*)"$/\1/' || true; }
APP=$(get APP_NAME)
{
  echo "APP_NAME=${APP:-X}"
  echo "GOOGLE_CLIENT_ID=$(get GOOGLE_CLIENT_ID)"
  echo "DASHSCOPE_API_KEY=$(get DASHSCOPE_API_KEY)"
  echo "DASHSCOPE_MODEL=$(get DASHSCOPE_MODEL)"
  echo "DATABASE_URL=$(get DATABASE_URL)"
  echo "FRONTEND_ORIGIN=$ORIGIN"
  echo "PUBLIC_URL=${ORIGIN:-https://$HOST_NAME}"
} > "$TMP/server.env"

git archive --format=tar.gz -o "$TMP/app.tar.gz" HEAD

SSH_OPTS=(-i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15)
echo "==> Uploading to $SSH_USER@$IP"
scp -q "${SSH_OPTS[@]}" "$TMP/app.tar.gz" "$TMP/server.env" deploy/oracle/setup.sh "$SSH_USER@$IP:/tmp/"
ssh "${SSH_OPTS[@]}" "$SSH_USER@$IP" "chmod 600 /tmp/server.env && sudo bash /tmp/setup.sh '$HOST_NAME' /tmp/app.tar.gz /tmp/server.env"

echo
echo "==> Checking https://$HOST_NAME (the first HTTPS certificate can take a minute)"
for i in $(seq 1 30); do
  if curl -fs "https://$HOST_NAME/healthz"; then echo; echo "Live: https://$HOST_NAME"; exit 0; fi
  sleep 4
done
echo "HTTPS isn't answering yet. Check that ports 80 and 443 are open in the Oracle subnet's security list."
exit 1
