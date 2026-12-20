#!/usr/bin/env bash
set -euo pipefail

SCENARIO="${1:-baseline}"
DURATION="${2:-3m}"
USERS="${3:-5}"
SPAWN_RATE="${4:-1}"
BYPASS_CACHE="${5:-true}"
HOST_URL="${6:-http://localhost:8000}"

STAMP="$(date +%Y%m%d-%H%M%S)"
OUT_DIR="$HOME/tanyata/evidence/${SCENARIO}-${STAMP}"
mkdir -p "$OUT_DIR"

{
  echo "=== free -h ==="
  free -h
  echo "=== kubectl top nodes ==="
  kubectl top nodes || true
  echo "=== kubectl top pods (tanyata & monitoring) ==="
  kubectl -n tanyata top pods || true
  kubectl -n monitoring top pods || true
  echo "=== pods & events ==="
  kubectl -n tanyata get pods -o wide || true
  kubectl -n tanyata get events --sort-by=.lastTimestamp | tail -n 30 || true
} > "$OUT_DIR/pre-snapshot.txt"

if [[ "$SCENARIO" == "oom-test" ]]; then
  echo "Mode oom-test: jalankan uji OOMKilled secara terpisah (jangan campur dengan baseline Skenario 1)."
  kubectl -n tanyata describe pod -l app=model-service > "$OUT_DIR/model-pod-describe.txt" || true
  exit 0
fi

if [[ -x "$HOME/tanyata/.venv/bin/locust" ]]; then
  BYPASS_CACHE="$BYPASS_CACHE" "$HOME/tanyata/.venv/bin/locust" \
    -f "$HOME/tanyata/loadtest/locustfile.py" \
    --headless \
    -u "$USERS" \
    -r "$SPAWN_RATE" \
    -t "$DURATION" \
    --host "$HOST_URL" \
    --csv "$OUT_DIR/locust" || true
fi

{
  echo "=== free -h ==="
  free -h
  echo "=== kubectl top pods ==="
  kubectl -n tanyata top pods || true
  echo "=== hpa ==="
  kubectl -n tanyata get hpa || true
} > "$OUT_DIR/post-snapshot.txt"

echo "Bukti tersimpan di: $OUT_DIR"
