#!/usr/bin/env bash
set -euo pipefail

TAG="${1:-v1.0}"
CLUSTER_NAME="${2:-tanyata}"

kind load docker-image "tanyata-model:${TAG}" --name "${CLUSTER_NAME}" || true
kind load docker-image "tanyata-backend:${TAG}" --name "${CLUSTER_NAME}" || true
kind load docker-image "tanyata-bot:${TAG}" --name "${CLUSTER_NAME}" || true

kubectl apply -f k8s/
kubectl -n tanyata rollout status deployment/model-service --timeout=180s || true
kubectl -n tanyata rollout status deployment/backend-service --timeout=180s || true
kubectl -n tanyata get pods -o wide
