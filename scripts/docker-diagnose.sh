#!/usr/bin/env bash
set -u

echo "=================================="
echo " ENTERPRISE CREDIT RISK ANALYTICS"
echo " DOCKER DIAGNOSTICS"
echo "=================================="

echo "[1] Current directory"
pwd

echo "[2] Docker version"
docker --version || exit 1

echo "[3] Docker Compose version"
docker compose version || exit 1

echo "[4] Searching Compose configuration"

COMPOSE_FILE=""

for file in compose.yaml compose.yml docker-compose.yaml docker-compose.yml; do
    if [ -f "$file" ]; then
        COMPOSE_FILE="$file"
        break
    fi
done

if [ -z "$COMPOSE_FILE" ]; then
    echo "ERROR: Compose configuration not found."
    echo "Inspecting repository..."
    find . -maxdepth 4 -type f \
      -not -path "./.git/*" \
      -not -path "./.venv/*" | sort | head -100
    exit 1
fi

echo "Found: $COMPOSE_FILE"

echo "[5] Validating configuration"
docker compose -f "$COMPOSE_FILE" config --quiet || exit 1

echo "[6] Compose configuration is valid."
