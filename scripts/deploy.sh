#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "${REPO_ROOT}"

TAG="${1:-v1.0}"
CLUSTER_NAME="${2:-tanyata}"

kubectl apply -f k8s/00-namespace.yaml

if ! kubectl -n tanyata get secret tanyata-secret >/dev/null 2>&1; then
  echo "ERROR: Secret 'tanyata-secret' belum ada di namespace 'tanyata'."
  echo "Buat dulu lewat terminal (jangan simpan token di Git):"
  echo "  kubectl -n tanyata create secret generic tanyata-secret --from-literal=TELEGRAM_BOT_TOKEN='<TOKEN_BOT_KAMU>' --dry-run=client -o yaml | kubectl apply -f -"
  exit 1
fi

if [[ "${SKIP_MODEL_LOAD:-0}" != "1" ]]; then
  kind load docker-image "tanyata-model:${TAG}" --name "${CLUSTER_NAME}"
fi
kind load docker-image "tanyata-backend:${TAG}" --name "${CLUSTER_NAME}"
kind load docker-image "tanyata-bot:${TAG}" --name "${CLUSTER_NAME}"

kubectl apply -f k8s/

kubectl -n tanyata rollout status deployment/redis --timeout=120s
kubectl -n tanyata rollout status deployment/model-service --timeout=180s
kubectl -n tanyata rollout status deployment/backend-service --timeout=120s
kubectl -n tanyata rollout status deployment/telegram-bot-service --timeout=120s

kubectl -n tanyata get pods -o wide
