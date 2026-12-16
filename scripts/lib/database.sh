# Shared database access for the maintenance scripts. Source it, never run it.
# Requires: infisical login with access to the target environment.
# For prod: also requires ~/.ssh/id_rsa with access to the prod server.

PROJECT_ID=9047f633-a675-497c-8ca2-1e75ffd95db9
SSH_HOST=193.181.23.235
SSH_USER=salt
TUNNEL_PORT=15432

get_secret() {
  infisical secrets get "$1" --env="$2" --projectId="$PROJECT_ID" --plain
}

urldecode() {
  python3 -c "import sys, urllib.parse; print(urllib.parse.unquote(sys.stdin.read().strip()))"
}

urlencode() {
  python3 -c "import sys, urllib.parse; print(urllib.parse.quote(sys.stdin.read().strip(), safe=''))"
}

# Opens the SSH tunnel to the prod Postgres on TUNNEL_PORT and closes it on exit.
open_prod_tunnel() {
  SSH_CTRL=$(mktemp -u)
  trap 'ssh -S "$SSH_CTRL" -O exit "$SSH_USER@$SSH_HOST" 2>/dev/null || true' EXIT
  echo "Opening SSH tunnel to prod (passphrase required)..." >&2
  ssh -i ~/.ssh/id_rsa -MS "$SSH_CTRL" -fNL "${TUNNEL_PORT}:127.0.0.1:5432" "$SSH_USER@$SSH_HOST"
}

# Sets DATABASE_URL (asyncpg) for the environment named in $1; prod goes through the tunnel.
set_database_url() {
  local env=$1 user pass name port=5432
  echo "Fetching $env credentials from Infisical..." >&2
  user=$(get_secret POSTGRES_USER "$env")
  pass=$(get_secret POSTGRES_PASSWORD "$env" | urldecode | urlencode)
  name=$(get_secret POSTGRES_DB "$env")
  if [[ "$env" == "prod" ]]; then
    open_prod_tunnel
    port=$TUNNEL_PORT
  fi
  DATABASE_URL="postgresql+asyncpg://${user}:${pass}@127.0.0.1:${port}/${name}"
  export DATABASE_URL
}
