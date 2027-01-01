---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: api-readme
    name: API Reference
    parent: api
    weight: -1
menu_name: docsplatform_{{.version}}
section_menu_id: api
url: /docs/platform/{{.version}}/api/
aliases:
- /docs/platform/{{.version}}/api/README/
- /docs/platform/{{.version}}/api/overview/
---

# KubeDB Platform API Reference

The **KubeDB Platform API Server** is the backend server of the KubeDB Platform. This page gives you both
the whole-system picture — what the server does, how it is put together, how
requests are authenticated and authorized, and how the pieces fit into typical
flows — and the entry point to the low-level, endpoint-by-endpoint reference. Every
endpoint on the per-group pages lists its HTTP method, path, authentication,
path/query parameters, and request/response shapes so you can implement a client
directly against it.

The server has two REST APIs:

| API | Base path | Availability | Documentation |
|---|---|---|---|
| v1 | `/api/v1` | `v1_only` and `dual` identity modes; a small set of routes in `v2_only` | This page and the per-group pages |
| v2 | `/api/v2` | Off by default; `dual` and `v2_only` identity modes only | [v2 overview](../api/v2/overview/), [interactive v2 reference](../api/reference-v2/) |

The identity mode is a server setting. The server defaults to `v1_only`, but new self-hosted installers
set `v2_only` starting with `v2026.11.15`. See
[v1 and v2](../api/v2/overview/#v1-and-v2) for what each mode serves.

The rest of this page describes v1 unless it says otherwise. All v1 routes are served under the
`/api/v1` prefix unless noted otherwise. The marketplace webhook service is a separate listener
rooted at `/marketplace/api/v1`.

A machine-readable [OpenAPI 3.0.3 specification](../api/openapi.yaml) of the v1 API is
also available (`openapi.yaml`) — load it into any OpenAPI tool (Swagger UI, Redoc,
`openapi-generator`) to explore the API or generate a client. A self-contained,
interactive [Swagger UI viewer](../api/reference/) (with the spec inlined) is also
published for this release — open it to browse and try every endpoint in the browser.

## Overview

The KubeDB Platform API Server combines an identity foundation (users, organizations, teams,
authentication) with a multi-cluster Kubernetes management platform providing:

- **Identity & access management** — users, organizations, teams, fine-grained authorization.
- **Cluster management** — import, provision, and operate Kubernetes clusters (hub/spoke via Open Cluster Management, Rancher, cloud providers).
- **A full Kubernetes API proxy** — the KubeDB Platform UI talks to member clusters through the KubeDB Platform API Server.
- **Licensing & contracts** — issuing and enforcing product licenses (KubeDB, KubeStash, KubeVault, Voyager, ...).
- **Billing & usage reporting** — usage aggregation, invoices, cloud-marketplace metering (AWS/Azure/GCP).
- **Monitoring & telemetry** — telemetry stack provisioning, Prometheus/Trickster auth proxying.

## System Architecture

![KubeDB Platform system architecture](../api/images/architecture.svg)

Key runtime facts:

- One binary, multiple subcommands. The default command is the API server; `marketplace`, `monitor`,
  `aggregator`, and `summary` run as separate processes for async/billing workloads.
- **NATS/JetStream** is the event backbone: member clusters push resource/usage events; `monitor` and
  `aggregator` consume them; the API server also uses NATS for its task manager and per-user credentials.
- **FluxCD (HelmRelease)** and **OCM (ManagedCluster)** are used to deploy KubeDB Platform features onto clusters and
  to manage hub→spoke relationships.
- Deployment modes are switched by `DEPLOYMENT_TYPE`: AppsCode-hosted, self-hosted (incl. offline
  installer), or AWS/GCP marketplace deployments. Some API groups only exist in specific modes (noted below).

## Authentication & Authorization

Most endpoints require a personal access token. How you can send it, and what else is accepted, depends
on the API version:

| | v1 (`/api/v1`) | v2 (`/api/v2`) |
|---|---|---|
| `Authorization: Bearer <YOUR_TOKEN>` | Yes | Yes |
| `Authorization: token <YOUR_TOKEN>` | Yes | No |
| `token` or `access_token` query parameter | Deprecated | No |
| HTTP Basic with an account password | Yes, with an OTP if 2FA is on | No |
| Session cookie (`i_like_ace` by default) | Only with a valid CSRF token | No |

Prefer the `Authorization` header in v1 too: a token in the URL can end up in logs. The v1 token-management
endpoints require HTTP Basic auth. In `v2_only`, the remaining v1 routes do not accept HTTP Basic. See [v2 authentication](../api/v2/overview/#authentication) for the
v2 token types.

The server supports several authentication mechanisms:

| Mechanism | Used by | Notes |
|---|---|---|
| Session cookie | Web console | Cookie-based sign-in; CSRF-protected |
| Personal access token / Bearer token | API clients, CLI | `Authorization: Bearer <t>`; v1 also takes `Authorization: token <t>` and, deprecated, `?token=` and `?access_token=` |
| Basic auth | v1 token management endpoints | With an OTP if 2FA is on |
| OAuth2 / OIDC | SSO; the KubeDB Platform API Server is both provider and consumer | `/accounts/login/oauth/*`, `/accounts/.well-known/openid-configuration` |
| LDAP | Enterprise sign-in sources | Configured by site admins |
| 2FA / WebAuthn | User accounts | TOTP, scratch tokens, security keys |
| License-based auth | Member clusters | Clusters authenticate with issued licenses / cluster tokens |
| Sudo | Site admins | Impersonate a user via `sudo` param/header |

Authorization is relationship-based (OpenFGA-style checks, shown as `authzCheck(<permission>)` in the
reference tables). Common middleware referenced in the API tables:

- **Token** — authenticated request required (`reqToken`).
- **Site admin** — platform administrator only.
- **Org context** — org resolved from path or `?org=` query; membership/ownership verified.
- **Cluster assignment** — resolves owner+cluster, loads cluster credentials, builds a Kubernetes client.
- **Public** — no authentication beyond baseline middleware.

Baseline middleware on every `/api/v1` route: optional-sign-in, NATS connection cleanup,
security headers (`nosniff`), API context, sudo support.

Request bodies on `/api/v1` are limited to 32 MiB by default. The v2 REST API has its own limit, 1 MiB by
default.

## API Groups

The v1 API surface is organized into the following logical groups. The Availability column applies to the
`v1_only` and `dual` identity modes; in `v2_only`, only [a small set of v1 routes](../api/v2/overview/#v1-and-v2)
remains. For the v2 services, see the [v2 overview](../api/v2/overview/#services).

| # | Group | Base path(s) | What it covers | Availability |
|---|-------|--------------|----------------|--------------|
| 1 | [Identity: Users & Settings](../api/users-settings/overview/) | `/api/v1/user`, `/api/v1/users` | Accounts, profile/security settings, tokens, credentials | always |
| 2 | [Identity: Organizations & Teams](../api/organizations-teams/overview/) | `/api/v1/orgs`, `/api/v1/teams` | Orgs, members, teams, org tokens | always |
| 3 | [Administration](../api/administration/overview/) | `/api/v1/admin`, `/api/v1/accounts/admin` | Admin console, site settings | always |
| 4 | [Authorization (Roles & Permissions)](../api/authorization/overview/) | `/api/v1/authz` | Custom roles & permissions | always |
| 5 | [Cluster Management (v1 + K8s proxy + Helm)](../api/cluster-management-v1/overview/) | `/api/v1/clusters` | Cluster lifecycle, Kubernetes proxy, Helm | always |
| 6 | [Cluster Management v2](../api/cluster-management-v2/overview/) | `/api/v1/clustersv2` | Hub-aware cluster API, subscriptions, gateways | always |
| 7 | [Multi-cluster (OCM hub/spoke)](../api/multicluster-ocm/overview/) | `/api/v1/clusters/:owner/:cluster/...` | Hub/spoke, cluster sets, feature sets | always |
| 8 | [Client Organizations](../api/client-organizations/overview/) | `/api/v1/user/client*`, `/api/v1/clusters/.../permission` | Managed-service client orgs | always |
| 9 | [Cloud Providers](../api/cloud-providers/overview/) | `/api/v1/clouds` | Provider discovery for provisioning | always |
| 10 | [Platform Installer](../api/ace-installer/overview/) | `/api/v1/ace-installer` | Self-host installer bundles | AppsCode-hosted only |
| 11 | [Platform Upgrade](../api/ace-upgrade/overview/) | `/api/v1/upgrade`, `/api/v1/clusters/.../upgrade` | Platform & cluster upgrades | always |
| 12 | [Licensing & Contracts](../api/licensing-contracts/overview/) | `/api/v1/contracts`, `/api/v1/user/contracts`, `/api/v1/register`, `/api/v1/license` | Contracts, licenses, registration | contracts: AppsCode-hosted |
| 13 | [Billing Dashboard & Usage Reports](../api/billing-dashboard/overview/) | `/api/v1/dashboard`, `/api/v1/user/dashboard`, `/api/v1/dbaas` | Usage reports & billing dashboards | billing-enabled deployments |
| 14 | [Marketplace](../api/marketplace/overview/) | `/api/v1/marketplaces` (separate service), `/api/v1/proxy/metered-billing` | Cloud-marketplace webhooks & metering | marketplace deployments |
| 15 | [Monitoring & Telemetry](../api/monitoring-telemetry/overview/) | `/api/v1/telemetry`, `/api/v1/trickster` | Telemetry stack, Trickster auth proxy | always |
| 16 | [Rancher Integration](../api/rancher/overview/) | `/api/v1/rancher` | Rancher sync & proxy | always |
| 17 | [Helm Chart Repositories](../api/chart-repositories/overview/) | `/api/v1/chartrepositories` | Helm chart repositories, charts, and versions (token required) | always |
| 18 | [Miscellaneous & Site Settings](../api/miscellaneous/overview/) | `/api/v1/version`, `/api/v1/markdown`, `/api/v1/branding`, ... | Version, markdown, health | always |

![KubeDB Platform /api/v1 API group map](../api/images/api-groups.svg)

## Typical Request Flows

### Cluster resource access via the Kubernetes proxy

![Kubernetes proxy request flow](../api/images/flow-proxy.svg)

### License issuance for a contract cluster

![License issuance flow](../api/images/flow-license.svg)

### Usage → billing pipeline

![Usage to billing pipeline](../api/images/flow-billing.svg)

## Deployment Modes

| Mode | `DEPLOYMENT_TYPE` | Notes |
|---|---|---|
| AppsCode-hosted (SaaS) | `Hosted` | Full surface incl. contracts admin, installer |
| Self-hosted | `SelfHostedProduction` (offline installs also set the separate `OfflineInstaller` flag) | Runs from a generated installer bundle; `/selfhost` console URL |
| AWS Marketplace | `AWSMarketplace` | Marketplace webhooks + AWS metering proxy enabled |
| GCP Marketplace | `GoogleCloudMarketplace` | Marketplace webhooks + GCP metering proxy enabled |
| Azure Marketplace | `AzureMarketplace` | Recognized marketplace mode (webhooks); no metering proxy wired up |

Feature gating summary:

- `AppsCodeHosted` → contracts admin APIs, installer APIs, org claim.
- `IsBillingEnabled()` → billing dashboard APIs (admin, user, usage reports).
- `DeploymentType` → which marketplace metering proxy (if any) is registered.
- License enforcement is compiled in (`ENFORCE_LICENSE=true`); the server validates its own license at startup.
