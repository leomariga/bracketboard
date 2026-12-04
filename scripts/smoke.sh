#!/bin/sh
# Smoke test: check that the app answers, retrying while it starts (and, behind HTTPS,
# while its certificate is issued). Usage: scripts/smoke.sh <url>
url="${1:?usage: scripts/smoke.sh <url>}"

for _ in $(seq 1 30); do
  if curl -fsS "$url/api/health" >/dev/null 2>&1 && curl -fsS "$url/" >/dev/null 2>&1; then
    echo "Smoke test passed: $url"
    exit 0
  fi
  sleep 3
done
echo "Smoke test failed: $url"
exit 1
