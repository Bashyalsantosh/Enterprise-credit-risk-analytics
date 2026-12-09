#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .ssh
[[ -f .ssh/lab_key ]] || ssh-keygen -q -t ed25519 -N '' -f .ssh/lab_key
chmod 600 .ssh/lab_key
docker compose -f lab/compose.yaml up -d --build --wait
