#!/usr/bin/env bash
set -euo pipefail

# Minimal deploy script for staging. Customize to your infra.
# Uses: DEPLOY_SSH_USER, DEPLOY_SSH_HOST, DOCKERHUB_USER, DOCKERHUB_TOKEN

echo "Deploy script starting (staging)"

if [ -z "${DEPLOY_SSH_HOST:-}" ] || [ -z "${DEPLOY_SSH_USER:-}" ]; then
  echo "No SSH target configured. Skipping remote deploy. You can implement your own steps here." >&2
  exit 0
fi

# Example: copy docker-compose and run on remote host (user must provide key via secret)
echo "Copying docker-compose to remote host $DEPLOY_SSH_USER@$DEPLOY_SSH_HOST"
scp -i ~/.ssh/deploy_key docker-compose.yml $DEPLOY_SSH_USER@$DEPLOY_SSH_HOST:~/docker-compose.yml
ssh -i ~/.ssh/deploy_key $DEPLOY_SSH_USER@$DEPLOY_SSH_HOST 'docker compose -f ~/docker-compose.yml pull && docker compose -f ~/docker-compose.yml up -d --force-recreate'

echo "Staging deploy completed"