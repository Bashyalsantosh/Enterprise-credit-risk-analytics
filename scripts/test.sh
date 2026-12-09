#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ansible-playbook --syntax-check playbooks/site.yml
ansible-playbook playbooks/site.yml
second=$(ansible-playbook playbooks/site.yml)
echo "$second"
if grep -qE 'changed=[1-9]' <<<"$second"; then
  echo "FAIL: not idempotent"; exit 1
fi
ansible all -m command -a "id deploy"
echo "PASS: all tests"
