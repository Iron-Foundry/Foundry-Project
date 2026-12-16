#!/usr/bin/env bash
set -euo pipefail
# Fills wom_metric_names from the pinned WOM metric names and RuneLite Chat
# Commands aliases. Run it after each wom.py upgrade.
#
# Usage:
#   ./scripts/sync-wom-metric-names.sh               # dry-run against dev
#   ./scripts/sync-wom-metric-names.sh --apply        # apply against dev
#   ./scripts/sync-wom-metric-names.sh --env=prod --apply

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
uv run python scripts/sync_wom_metric_names.py $DRY_RUN
