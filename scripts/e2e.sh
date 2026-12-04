#!/bin/sh
# End-to-end tests: start the production image in an isolated compose project,
# run Playwright against it, and always clean up. Used by `make e2e`.
cd "$(dirname "$0")/.." || exit 1
compose() { docker compose -f compose.test.yaml "$@"; }

compose build || exit 1
compose up -d --wait --wait-timeout 120 server && compose run --rm e2e
status=$?
if [ "$status" -ne 0 ]; then
  compose logs server
fi
compose down --volumes --remove-orphans
exit "$status"
