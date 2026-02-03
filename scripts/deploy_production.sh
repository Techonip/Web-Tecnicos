#!/usr/bin/env bash
set -euo pipefail

# Minimal production deploy script. Customize carefully.
# Uses: DEPLOY_SSH_USER, DEPLOY_SSH_HOST, DOCKERHUB_USER, DOCKERHUB_TOKEN

echo "Production deploy starting"

if [ -z "${DEPLOY_SSH_HOST:-}" ] || [ -z "${DEPLOY_SSH_USER:-}" ]; then
  echo "No SSH target configured for production. Exiting." >&2
  exit 1
fi

# Example: pull and restart services on prod host
scp -i ~/.ssh/deploy_key docker-compose.yml $DEPLOY_SSH_USER@$DEPLOY_SSH_HOST:~/docker-compose.yml
ssh -i ~/.ssh/deploy_key $DEPLOY_SSH_USER@$DEPLOY_SSH_HOST 'docker compose -f ~/docker-compose.yml pull && docker compose -f ~/docker-compose.yml up -d --force-recreate'

echo "Production deploy completed"