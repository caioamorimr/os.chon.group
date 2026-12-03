#!/usr/bin/env bash
# Build and publish the site.   DEPLOY_TARGET=user@server:/var/www/os.chon.group/ ./deploy/deploy.sh
#
# stats.json is written on the server by cron (scripts/fetch-stats.py), so the sync must never touch it:
#   - the main rsync excludes it (an excluded file is neither overwritten nor deleted by --delete);
#   - a second rsync with --ignore-existing copies the snapshot from the build only if the server has none yet.
set -euo pipefail
cd "$(dirname "$0")/.."

: "${DEPLOY_TARGET:?set DEPLOY_TARGET, e.g. user@server:/var/www/os.chon.group/}"
SSH_OPTS="${DEPLOY_SSH_OPTS:-}"

npm ci
npm run ci        # validate manifest + astro check + tests + build

rsync -rltz --delete --exclude 'stats.json' -e "ssh ${SSH_OPTS}" dist/ "${DEPLOY_TARGET}"
rsync -rltz --ignore-existing -e "ssh ${SSH_OPTS}" dist/stats.json "${DEPLOY_TARGET}"
echo "deployed to ${DEPLOY_TARGET}"
