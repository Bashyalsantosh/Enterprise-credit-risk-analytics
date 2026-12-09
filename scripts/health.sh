#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose -f lab/compose.yaml ps
ansible all -m ping
ansible all -m command -a "df -h /"
docker compose -f lab/compose.yaml logs --tail=10
