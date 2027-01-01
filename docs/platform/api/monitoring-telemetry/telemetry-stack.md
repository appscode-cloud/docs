---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: api-monitoring-telemetry-telemetry-stack
    name: Telemetry Stack
    parent: api-monitoring-telemetry
    weight: 10
menu_name: docsplatform_{{.version}}
section_menu_id: api
---

# Telemetry Stack

These endpoints manage the telemetry (observability) stack of an organization. A
**monitoring cluster** is one of the owner's imported clusters that has been designated to
receive telemetry from other clusters. The APIs here list monitoring clusters, install the
OpenTelemetry-based telemetry stack on a cluster, generate the `appscode-otel-stack` Helm
values that *target* clusters use to ship data to a monitoring cluster, expose the
monitoring cluster's ingress host, metrics backend and retention options, enable centralized
monitoring on the hub cluster, and list the tenants it serves.

All paths below are relative to the API base `/api/v1`; the full prefix for this page is
`/api/v1/telemetry`.

**Auth:** every endpoint on this page requires a bearer **token**. Endpoints that read a
monitoring cluster by name also require the caller to be `{owner}` itself or a member of the
`{owner}` organization. The others use the caller's own credentials for the cluster. `{owner}`
is the slug of an organization or user that owns the cluster.

A documented call looks like:

```
curl -H "Authorization: token $AKP_TOKEN" \
  "https://<akp-host>/api/v1/telemetry/appscode/monitoring-clusters?targetClusterName=arnob-dev"
```

---

## Monitoring clusters

### GET /telemetry/{owner}/monitoring-clusters

Returns the names of clusters imported by the owner that are configured as monitoring
clusters, optionally filtered to the region of a target cluster.

- **Auth:** token; the caller must be `{owner}` itself or a member of the `{owner}` organization.

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug that owns the clusters. |

**Query parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `targetClusterName` | string | No* | Name of the target cluster used to determine the region filter. Only monitoring clusters in the same region as this cluster are returned. |

> \* Marked optional in the schema, but the region-resolution step needs a resolvable
> target cluster. In practice call it with `targetClusterName` set; omitting it can fail
> to resolve cluster info (see verification note below).

**Response `200`:** a JSON array of monitoring cluster names.

```json
["arnob-monitoring"]
```

> **Verified:** `GET` returned `200` against `appscode/arnob-monitoring` (with
> `?targetClusterName=arnob-dev`) on 2026-07-14. Without `targetClusterName` the call
> returned `500` (`cluster info not found`) because the region filter could not resolve a
> target cluster.

---

### POST /telemetry/{owner}/{cluster}/stack

Creates a `TelemetryStack` custom resource on the given cluster and marks that cluster as a
monitoring cluster. This is the install step for the telemetry stack.

- **Auth:** token + cluster assignment (the caller's own credentials for the cluster are used).

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug that owns the cluster. |
| `cluster` | string | Name of the cluster to turn into a monitoring cluster. |

**Request body** (`CreateTelemetryStackRequest`):

```json
{
  "name": "appscode-otel-stack",
  "namespace": "monitoring",
  "spec": {
    "...": "TelemetryStackSpec (go.open-pulse.dev/tenant-operator)"
  }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | No | Name of the `TelemetryStack` resource to create. |
| `namespace` | string | No | Namespace in which to create it. |
| `spec` | object | No | A `TelemetryStackSpec` (from `go.open-pulse.dev/tenant-operator`), modeled as a free-form Kubernetes object. Its fields are passed through to the cluster verbatim; see the tenant-operator TelemetryStack concept rather than treating these as fixed API fields. |

**Response `200`:** the created `TelemetryStack` object — an arbitrary Kubernetes object
returned verbatim from the cluster.

```json
{
  "apiVersion": "monitoring.open-pulse.dev/v1alpha1",
  "kind": "TelemetryStack",
  "metadata": { "name": "appscode-otel-stack", "namespace": "monitoring" },
  "spec": { "...": "..." }
}
```

> Not verified live — this is a `POST` (mutating) request and is documented from the schema
> only.

---

### GET /telemetry/{owner}/{cluster}/values/appscode-otel-stack

Returns the Helm values for the `opentelemetry-kube-stack` chart to install on a *target*
cluster so that it ships telemetry to the given monitoring cluster.

- **Auth:** token; the caller must be `{owner}` itself or a member of the `{owner}` organization.

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the monitoring cluster the values point at. |

**Query parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `targetClusterName` | string | Yes | Name of the target cluster the values are generated for. |

**Response `200`:** a dynamic Helm values object for the `appscode-otel-stack` chart
(an arbitrary Kubernetes/values object). Shape depends on the chart; a truncated,
sanitized example:

```json
{
  "opentelemetry-kube-stack": {
    "clusterName": "arnob-dev",
    "collectors": {
      "cluster": {
        "config": {
          "exporters": {
            "clickhouse": {
              "endpoint": "https://prom-label-proxy.monitoring.svc.cluster.local:10001/?database=default&secure=true&http_path=/api/v1/logs"
            },
            "prometheusremotewrite": {
              "endpoint": "https://prom-label-proxy.monitoring.svc.cluster.local:10001/api/v1/receive"
            }
          }
        }
      }
    }
  }
}
```

> **Verified:** `GET` returned `200` against `appscode/arnob-monitoring` (with
> `?targetClusterName=arnob-dev`) on 2026-07-14.

---

### GET /telemetry/{owner}/{cluster}/stack/host

Returns the ingress host (hostname or IP) of the given monitoring cluster, used by
telemetry collectors as their upstream endpoint.

- **Auth:** token; the caller must be `{owner}` itself or a member of the `{owner}` organization.

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the monitoring cluster. |

**Response `200`:** a JSON string with the host.

```json
"10.2.0.136"
```

> **Verified:** `GET` returned `200` against `appscode/arnob-monitoring` on 2026-07-14.

---

### GET /telemetry/{owner}/{cluster}/stack/victoria-metrics

Reports whether the `TelemetryStack` of the given monitoring cluster stores metrics in
VictoriaMetrics.

- **Auth:** token; the caller must be `{owner}` itself or a member of the `{owner}` organization.

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the monitoring cluster. |

**Response `200`:** a JSON boolean. `false` means the stack uses another metrics backend,
such as Thanos.

```json
true
```

**Errors:** `403` when the caller is not an organization member; `500` when the owner, the
cluster, or its `TelemetryStack` cannot be read.

---

### GET /telemetry/{owner}/{cluster}/stack/metrics-retentions

Lists the Thanos metrics retentions that a tenant of this monitoring cluster can pick from.

- **Auth:** token; the caller must be `{owner}` itself or a member of the `{owner}` organization.

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the monitoring cluster. |

**Response `200`:** a JSON array of retention options. The array is empty when the stack does
not use Thanos, or has no Thanos compactor configured.

```json
[
  { "raw": "7d", "fiveMinutes": "30d", "oneHour": "180d", "storageSize": "50Gi" }
]
```

| Field | Type | Description |
|-------|------|-------------|
| `raw` | string | Retention of raw samples. |
| `fiveMinutes` | string | Retention of 5-minute downsampled data. |
| `oneHour` | string | Retention of 1-hour downsampled data. |
| `storageSize` | string | Compactor storage size for this retention, when it overrides the stack default. |

**Errors:** `403` when the caller is not an organization member; `500` when the owner, the
cluster, or its `TelemetryStack` cannot be read.

---

### GET /telemetry/{owner}/{cluster}/stack/logs-retentions

Lists the VictoriaLogs retentions that a tenant of this monitoring cluster can pick from.

- **Auth:** token; the caller must be `{owner}` itself or a member of the `{owner}` organization.

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the monitoring cluster. |

**Response `200`:** a JSON array of retention options. The array is empty when the stack does
not use VictoriaLogs (for example, when logs are stored in ClickHouse).

```json
[
  { "retention": "30d", "storageSize": "100Gi" }
]
```

| Field | Type | Description |
|-------|------|-------------|
| `retention` | string | Log retention period. |
| `storageSize` | string | Storage size for this retention. |

**Errors:** `403` when the caller is not an organization member; `500` when the owner, the
cluster, or its `TelemetryStack` cannot be read.

---

## Centralized monitoring

### GET /telemetry/{owner}/{cluster}/centralized-monitoring

Reports which of the features that centralized monitoring needs are enabled on the cluster.

- **Auth:** token + cluster assignment (the caller's own credentials for the cluster are used).

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the hub cluster. |

**Response `200`:**

```json
{
  "enabled": false,
  "features": {
    "config-syncer": true,
    "thanos-operator": true,
    "prom-label-proxy": false,
    "tenant-operator": false
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | boolean | `true` only when every feature in `features` is enabled. |
| `features` | object | Map of feature name to whether it is enabled. |

---

### POST /telemetry/{owner}/{cluster}/centralized-monitoring

Starts installing the centralized monitoring features that the cluster lacks, as a background
task. The cluster must be the OCM hub cluster.

- **Auth:** token + cluster assignment (the caller's own credentials for the cluster are used).

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the hub cluster. |

**Query parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `response-id` | string | No | Identifier for the task's progress messages. Generated when omitted. |
| `notify` | boolean | No | Whether to send progress notifications (defaults to `true`). |

**Request body:** none.

**Response `200`:** a `TaskResponse` for the submitted task.

```json
{ "id": "<task-id>", "subject": "<nats-subject>" }
```

**Response `204`:** every feature is already enabled, so nothing was started.

**Errors:** `400` when the cluster is not the hub cluster.

---

## Tenants

### GET /telemetry/{owner}/{cluster}/tenants/ownerlist

Lists the `Tenant` custom resources present on the given monitoring cluster, returning a
map of tenant owner identifier (`ace.user.{id}`) to the KubeDB Platform user/organization name.

- **Auth:** token + cluster assignment (the caller's own credentials for the cluster are used).

**Path parameters:**

| Name | Type | Description |
|------|------|-------------|
| `owner` | string | Organization (or user) slug. |
| `cluster` | string | Name of the monitoring cluster. |

**Response `200`:** a JSON object mapping tenant owner id to name.

```json
{
  "ace.user.3": "appscode"
}
```

> **Verified:** `GET` returned `200` against `appscode/arnob-monitoring` on 2026-07-14.
