---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: api-v2-overview
    name: Overview
    parent: api-v2
    weight: 1
menu_name: docsplatform_{{.version}}
section_menu_id: api
---

# REST API v2

The v2 REST API is served under `/api/v2`. It is a token-only JSON API with one error format, and
it sits beside the [v1 API](../../) under `/api/v1`.

The [interactive v2 reference](../../reference-v2/) lists the parameters, request bodies, and responses
of the operations on this page.

## Availability

The v2 REST API is **off by default**. It is served when both of these are true:

- The REST API is enabled on the server (`[rest] ENABLED`).
- The server runs in the `dual` or `v2_only` identity mode. The server defaults to `v1_only`, but new
  self-hosted installers set `v2_only` starting with `v2026.11.15`.

Otherwise, v2 REST paths return `404`.

Set the identity mode with `global.akp.mode` in the values of the `ace` chart. In the `values.yaml` of the
`akp-installer` or `ace-installer` chart, that is:

```yaml
helm:
  releases:
    ace:
      values:
        global:
          akp:
            mode: v2_only   # or dual
```

Both modes also need Casdoor and the Gateway, so choose the mode in the installer, which fills in the
related values.

The mode alone does not turn on the REST API. That is a separate setting in the server's `app.ini`:

```ini
[rest]
ENABLED = true
```

As of `v2026.11.15`, the `ace` chart has no value for this setting.

An operation can also depend on your permissions and on the type of deployment.

## Authentication

Send an access token in the `Authorization` header of every request:

```
Authorization: Bearer <YOUR_TOKEN>
```

| Token | Use |
|---|---|
| Personal access token (`akp_pat_...`) | Acts as its owner, limited to the scope of the token |
| Robot token (`akp_bot_...`) | Machine access for an organization |
| Existing 40-character hexadecimal token | Tokens issued for the v1 API |

A scoped token is refused with `403` on operations that its scope cannot name, such as its owner's personal
settings, credentials, and tokens.

In the `dual` identity mode, clients that only support HTTP Basic can send a 40-character hexadecimal token as
the user name or the password. In `v2_only`, HTTP Basic is not accepted.

These do **not** authenticate a v2 REST request, and return `401`:

- Session cookies
- Tokens in the URL (`?token=` or `?access_token=`)
- HTTP Basic with an account password
- OAuth2 JWT access tokens, in the `v2_only` identity mode
- The v1 `Authorization: token <YOUR_TOKEN>` form

A token is required even for operations whose reference description says that no sign-in is needed.

Create tokens in the web console. The REST API does not issue them. Cross-origin browser
requests (CORS) are not enabled.

## Requests and Responses

- Request and response bodies are JSON. Field names are in camel case, such as `roleIds`.
- 64-bit integers are JSON strings (`"12"`), enums are names (`"TEAM_TYPE_BASIC"`), and timestamps are
  RFC 3339.
- An unknown JSON field or query parameter is rejected with `400`.
- A request body can be up to 1 MiB by default. A larger body is refused with `429`.
- Responses carry an `X-Request-Id` header, except the `401` for a token in the URL and the `501` for an
  operation that `v2_only` does not serve. You can send your own, up to 64 characters from
  `A-Z a-z 0-9 . _ -`. Quote it when you contact support.

### Success statuses

| Status | Meaning |
|---|---|
| `200` | Success, unless the operation states another status |
| `201` | The resource was created |
| `202` | The work was accepted and continues in the background. Most of these responses identify the operation |
| `204` | Success with no response body, used by most deletes and a few other changes |

The reference gives the status of each operation.

### Custom methods

Actions other than create, read, update, and delete are a `:verb` suffix on the resource path:

```
POST /api/v2/owners/{owner}/clusters/{name}/databases/{uuid}:restart
GET  /api/v2/users:search?query=ali
```

The colon is part of the path. In shell scripts, write `${UUID}:restart` rather than `$UUID:restart`,
because some shells treat the colon as a modifier.

## Errors

Errors are JSON in the `google.rpc.Status` format, with a matching HTTP status. Most carry these `details`:

```json
{
  "code": 7,
  "message": "...",
  "details": [
    {"@type": "type.googleapis.com/google.rpc.ErrorInfo", "reason": "ORG_SSO_REQUIRED", "domain": "akp"},
    {"@type": "type.googleapis.com/google.rpc.RequestInfo", "requestId": "..."}
  ]
}
```

Use the HTTP status and `reason` in your code, not the text of `message`. `code` is the numeric
`google.rpc.Code`, not the HTTP status.

| Status | Cause |
|---|---|
| `400` | Invalid argument or failed precondition. Validation errors add a `BadRequest` detail with the fields at fault |
| `401` | Missing, invalid, or unsupported credential |
| `403` | The caller or the token does not have the permission |
| `404` | Not found, or the v2 REST API is not enabled |
| `405` | The path exists, but not with this HTTP method |
| `409` | The resource already exists, or the request conflicts with another change |
| `429` | Rate limit exceeded: see the `Retry-After` header. Also a request body over the size limit |
| `500` | Internal error |
| `501` | Not available on this server or in this identity mode |
| `503` | Temporarily unavailable. Retry later |

## Pagination

Most lists return all their items in one response. Two database lists are paged: databases, and the backup
sessions of a database. They take these query parameters:

- `pageSize`: the number of items to return. Without it, the database list returns every database, and the
  backup session list returns 50 sessions. Backup sessions are limited to 200 a page.
- `pageToken`: the number of items to skip. Leave it out for the first page.

The response has a `pagination` object with `total`, `count`, and `pageSize`. There is no next-page token in
the response: for the next page, send the number of items you have read so far as `pageToken`, and stop at
`total`.

## Rate Limits

Limits are on by default. Each token has a separate allowance for each class of operation:

| Class | Operations | Per minute | Burst |
|---|---|---|---|
| `READ` | Most `GET` requests | 600 | 100 |
| `WRITE` | Most changes | 120 | 30 |
| `HEAVY` | Expensive operations, such as report downloads | 20 | 5 |

These limits also apply:

- 3000 requests per minute for an organization's own tokens together.
- 1200 requests per minute from one IP address.
- 30 failed authentication attempts per minute from one IP address.

Responses to authenticated requests carry `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`
(a Unix time), and `X-RateLimit-Class`. A refused request returns `429` with `Retry-After`, in seconds.

## Examples

```bash
export HOST=https://akp.example.com
export TOKEN=<YOUR_TOKEN>
```

Get the authenticated user:

```bash
curl -H "Authorization: Bearer $TOKEN" "$HOST/api/v2/user"
```

List the teams of an organization:

```bash
curl -H "Authorization: Bearer $TOKEN" "$HOST/api/v2/organizations/acme/teams"
```

Create a team, which returns `201`:

```bash
curl -X POST "$HOST/api/v2/organizations/acme/teams" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"ops","type":"TEAM_TYPE_BASIC","permission":"TEAM_PERMISSION_READ"}'
```

Delete a team, which returns `204`:

```bash
curl -X DELETE -H "Authorization: Bearer $TOKEN" "$HOST/api/v2/teams/12"
```

Get the second page of databases on a cluster, 20 at a time:

```bash
curl -H "Authorization: Bearer $TOKEN" \
  "$HOST/api/v2/owners/acme/clusters/prod/databases?pageSize=20&pageToken=20"
```

Restart a database, which returns `202`:

```bash
curl -X POST "$HOST/api/v2/owners/acme/clusters/prod/databases/${UUID}:restart" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

## Services

The interactive reference groups operations by service. It currently covers 521 operations in 67 services:
289 `GET`, 141 `POST`, 42 `PUT`, and 49 `DELETE`. It is not a complete list: the platform backup
operations are not included yet.

The last column says whether the operations are served in the `v2_only` identity mode. Those that are not
return `501` there.

`akp.dbaas.v2.DatabaseService` works on PostgreSQL databases, and only 10 of its 53 operations are implemented:
list, get, create, delete, restart, resize, and upgrade a database, list and get its backup sessions, and delete
its backup configuration. The others return `501` in every identity mode, or `403` to a scoped token.

| Service | Covers | Operations | In `v2_only` |
|---|---|---|---|
| `akp.admin.v2.AuthSourceService` | Site sign-in sources (LDAP, OAuth2) | 6 | no |
| `akp.admin.v2.ConsoleService` | Site administration console | 11 | yes |
| `akp.admin.v2.ExternalOAuthService` | OAuth2 applications used with cloud providers | 4 | no |
| `akp.admin.v2.SiteSettingsService` | Who may sign up and create organizations | 7 | yes |
| `akp.admin.v2.UserService` | Accounts, for administrators | 9 | all but 5 |
| `akp.authz.v2.PermissionService` | What the caller may do on an object | 2 | yes |
| `akp.authz.v2.RoleService` | Custom roles of an organization | 7 | yes |
| `akp.billing.v2.LicenseAdminService` | Licensed accounts, clusters and events, for administrators | 16 | yes |
| `akp.billing.v2.LicensedClusterService` | Licensed clusters of an account | 9 | yes |
| `akp.billing.v2.MarketplaceService` | Cloud marketplace subscriptions, for administrators | 4 | yes |
| `akp.billing.v2.NamespaceReportService` | DBaaS namespace reports | 2 | yes |
| `akp.billing.v2.SystemOutageService` | Recorded outages, for administrators | 3 | yes |
| `akp.billing.v2.UsageReportService` | Monthly usage reports | 15 | yes |
| `akp.branding.v2.BrandingService` | Platform name, logo and colors | 2 | yes |
| `akp.chart.v2.ChartRepositoryService` | Helm chart repositories, charts and versions | 3 | yes |
| `akp.cloud.v2.CloudService` | Regions, machine types, Kubernetes versions and clusters of a cloud account | 28 | yes |
| `akp.cluster.v2.ClusterService` | Imported cluster records | 18 | yes |
| `akp.cluster.v2.CommandService` | kubectl plugins against a cluster | 1 | yes |
| `akp.cluster.v2.HubService` | Hub clusters of an account | 1 | yes |
| `akp.cluster.v2.LifecycleService` | Import, connect, reconfigure, upgrade and remove clusters | 15 | yes |
| `akp.cluster.v2.OperationService` | Status of operations the caller started | 1 | yes |
| `akp.cluster.v2.PresetService` | Feature presets of managed clusters | 1 | yes |
| `akp.cluster.v2.ProfileService` | Cluster profiles | 1 | yes |
| `akp.cluster.v2.ResourceService` | Kubernetes objects of a connected cluster | 23 | yes |
| `akp.cluster.v2.SubscriptionService` | Inbox notifications of a cluster, namespace or object | 3 | yes |
| `akp.cluster.v2.VirtualClusterService` | Virtual clusters (vCluster) | 2 | yes |
| `akp.contract.v2.AdminService` | Contracts of every account, for administrators | 18 | yes |
| `akp.contract.v2.ContractService` | Contracts of an account and their clusters | 18 | yes |
| `akp.dbaas.v2.DatabaseService` | Managed PostgreSQL databases and their backup sessions | 53 | 10 |
| `akp.editor.v2.EditorService` | Render and apply resource editor charts | 9 | yes |
| `akp.editor.v2.PackageService` | Charts, bundles and install orders | 9 | yes |
| `akp.helm.v2.HelmConfigService` | How Helm stores releases on a cluster | 3 | yes |
| `akp.helm.v2.ReleaseService` | Helm releases of a cluster | 9 | yes |
| `akp.installer.v2.InstallerService` | Self-hosted installers | 16 | yes |
| `akp.learn.v2.CertificateService` | Course certificate verification | 1 | yes |
| `akp.learn.v2.CourseService` | Courses, chapters and videos | 12 | yes |
| `akp.learn.v2.LearnerService` | The caller's enrollments and certificates | 5 | yes |
| `akp.misc.v2.MarkdownService` | Render Markdown | 1 | yes |
| `akp.misc.v2.MiscService` | Server version | 1 | yes |
| `akp.misc.v2.ServerInfoService` | How the server is set up | 1 | yes |
| `akp.ocm.v2.ClientOrgService` | Users of a client organization on a cluster | 6 | yes |
| `akp.ocm.v2.ClusterAuthService` | Hub users and their permissions | 8 | yes |
| `akp.ocm.v2.ClusterSetService` | Cluster sets of a hub | 11 | yes |
| `akp.ocm.v2.FeatureSetService` | Feature sets of cluster sets | 9 | yes |
| `akp.ocm.v2.ManagedClusterService` | Managed (spoke) clusters of a hub | 10 | yes |
| `akp.org.v2.AuthSourceService` | SSO configuration of an organization | 4 | no |
| `akp.org.v2.MemberService` | Members of an organization | 9 | all but 2 |
| `akp.org.v2.OrganizationService` | Organizations | 14 | yes |
| `akp.org.v2.TeamService` | Teams and their members | 9 | yes |
| `akp.org.v2.TokenService` | Tokens of an organization | 6 | all but 2 |
| `akp.rancher.v2.RancherService` | Rancher integration | 2 | yes |
| `akp.settings.v2.AccountService` | Email addresses and linked sign-in accounts | 5 | no |
| `akp.settings.v2.OAuth2ApplicationService` | OAuth2 applications and grants | 6 | no |
| `akp.settings.v2.ProfileService` | Profile, avatar and preferences | 7 | yes |
| `akp.settings.v2.TokenService` | The caller's access tokens | 3 | no |
| `akp.settings.v2.UserOrganizationService` | Organizations the caller belongs to | 3 | yes |
| `akp.telemetry.v2.TelemetryService` | Monitoring stacks and collectors | 10 | yes |
| `akp.upgrade.v2.ClusterUpgradeService` | Upgrades of platform components in clusters | 8 | yes |
| `akp.upgrade.v2.PlatformUpgradeService` | Upgrades of the platform itself | 5 | yes |
| `akp.user.v2.AccessTokenService` | Delete an access token | 1 | no |
| `akp.user.v2.ClientOrganizationService` | Client organizations | 8 | yes |
| `akp.user.v2.CloudCredentialService` | Cloud credentials and storage buckets | 4 | yes |
| `akp.user.v2.DeployOrderService` | Stored Helm package orders | 5 | yes |
| `akp.user.v2.EmailService` | The caller's email addresses | 3 | no |
| `akp.user.v2.FollowService` | Followers | 5 | yes |
| `akp.user.v2.NatsService` | Resource history of a cluster | 1 | yes |
| `akp.user.v2.UserService` | Find accounts; the caller's teams, clusters and subscriptions | 9 | yes |

## Not Available over REST

- **Operations that issue or reveal secrets**: kubeconfigs, install commands that contain a token, access
  token and OAuth2 client secret creation, license issuance, database passwords, and stored cloud credentials.
- **Browser sign-in and account security**: two-factor authentication, security keys, sessions,
  password changes, and account deletion.
- **Cluster agent operations**: calls that the platform's own agents make from a cluster, and NATS credentials.
- **Pod log streaming**.

## v1 and v2

| Identity mode | v1 (`/api/v1`) | v2 REST (`/api/v2`) |
|---|---|---|
| `v1_only` | All routes | Not served (`404`) |
| `dual` | All routes | Served when enabled |
| `v2_only` | Only the routes listed below | Served when enabled |

Moving to `dual` does not remove any v1 route, so you can move clients one at a time. In `v2_only`, these v1
routes remain:

- The Kubernetes proxy of a cluster: `/api/v1/clusters/:owner/:cluster/proxy/...`
- `GET /api/v1/orgs/:orgname/is-owner`
- `GET /api/v1/ace-installer/versions` (AppsCode-hosted only)
- `GET /api/v1/trickster/auth/:uidcid/*`
- The routes used for external console integration:
  - `POST /api/v1/admin/users`
  - `PATCH` and `DELETE /api/v1/admin/users/:username`
  - `POST /api/v1/admin/users/:username/update`
  - `POST /api/v1/admin/users/:username/change-password`
  - `POST /api/v1/user/signin`
  - `GET` and `POST /api/v1/user/signout`
  - `POST /api/v1/user/settings/profile`
  - `POST /api/v1/user/client/create`
  - `POST /api/v1/user/client/:orgname/add-cluster`
  - `POST /api/v1/clusters/:owner/:cluster/permission/user/create`
  - `GET /api/v1/clusters/:owner/:cluster/permission/user/:id/kubeconfig`

When you move a client from v1 to v2:

- Send `Authorization: Bearer <YOUR_TOKEN>` instead of `Authorization: token <YOUR_TOKEN>`, and remove tokens
  from URLs.
- Use the v2 paths and bodies from the reference. Changing the prefix is not enough.
- Read errors from the `google.rpc.Status` body.
- Expect 64-bit IDs as strings.
