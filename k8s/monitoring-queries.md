# Query Prometheus & Bukti OS (Tanyata)

- **CPU per pod (namespace tanyata):**
  `sum(rate(container_cpu_usage_seconds_total{namespace="tanyata",container!=""}[1m])) by (pod)`
- **Working set / RSS memori per pod:**
  `sum(container_memory_working_set_bytes{namespace="tanyata",container!=""}) by (pod)`
- **CFS CPU throttling ratio:**
  `sum(rate(container_cpu_cfs_throttled_periods_total{namespace="tanyata"}[1m])) by (pod) / sum(rate(container_cpu_cfs_periods_total{namespace="tanyata"}[1m])) by (pod)`
- **HPA replicas `model-service`:**
  `kube_horizontalpodautoscaler_status_current_replicas{namespace="tanyata",horizontalpodautoscaler="model-service-hpa"}`
- **OOMKilled events (pakai huruf O, bukan angka 0):**
  `kube_pod_container_status_last_terminated_reason{namespace="tanyata",reason="OOMKilled"}`
