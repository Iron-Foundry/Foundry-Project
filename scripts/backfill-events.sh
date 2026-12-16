#!/usr/bin/env bash
set -euo pipefail
# Runs the event backfill/reparse script using Infisical credentials.
# Requires: infisical login with access to the target environment.
# For prod: also requires ~/.ssh/id_rsa with access to prod server.
#
# Usage:
#   ./scripts/backfill-events.sh               # dry-run against dev
#   ./scripts/backfill-events.sh --apply        # apply against dev
#   ./scripts/backfill-events.sh --env=prod     # dry-run against prod
#   ./scripts/backfill-events.sh --env=prod --apply

source "$(dirname "$0")/lib/database.sh"

ENV=dev
DRY_RUN="--dry-run"
for arg in "$@"; do
  case "$arg" in
    --env=*) ENV="${arg#--env=}" ;;
    --apply) DRY_RUN="" ;;
  esac
done

set_database_url "$ENV"

cd "$(dirname "$0")/../api-backend"
echo "--- Populating user_accounts from users.rsn ---"
uv run python scripts/populate_user_accounts.py $DRY_RUN
echo "--- Repairing events with variable tags ---"
uv run python scripts/repair_tagged_broadcasts.py $DRY_RUN
echo "--- Reparsing events ---"
uv run python scripts/reparse_events.py $DRY_RUN
