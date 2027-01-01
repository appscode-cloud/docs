---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: cluster-upgrade
    name: Upgrade ACE Clusters
    parent: cluster-management
    weight: 80
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---

# Upgrade the KubeDB Platform: Management, Imported, and Spoke Clusters

## Overview

This guide is the standard procedure for moving a self-hosted **KubeDB Platform** deployment to a
new release. It covers upgrading every cluster tier and the checks to run before and after the
upgrade. If something goes wrong, see [Troubleshooting](../troubleshooting.md).

---

## Architecture

```
                    ┌─────────────────────────────────┐
                    │       Management Cluster         │
                    │  (KubeDB Platform control plane) │
                    └────────────────┬────────────────┘
                                     │
                  ┌──────────────────┼──────────────────┐
                  │                  │                  │
   ┌──────────────▼──────┐  ┌────────▼────────┐   ┌─────▼──────────┐
   │ KubeDB Platform     │  │ Imported Cluster │  │ Spoke Cluster  │
   │ Cluster (management)│  │ (generic import) │  │ (generic import│
   └─────────────────────┘  └─────────────────┘   └────────────────┘
```

| Tier | What it is | Where you upgrade it |
|---|---|---|
| **Management (hub) cluster** | The cluster that runs the KubeDB Platform itself (the `akp-installer` or `ace-installer` release and the `ace` namespace). | **Platform UI → Site Administration → ACE Upgrade** |
| **Spoke cluster** | A cluster joined to a hub and grouped in a **ClusterSet**. | **Hub UI → ClusterSet → spoke → Update ACE resources** |
| **Imported cluster** | A cluster imported directly into the platform, without a hub. | **Console → Clusters → cluster → Settings → Upgrade ACE Resources** |

See [Cluster Types & Feature Sets](../hub-and-spoke-featuresets.md) if you are not sure which tier
a cluster belongs to.

Each tier is upgraded separately; the order matters:

1. Run the [Pre-checks](#pre-checks) and fix anything that is not healthy.
2. [Download the new installer values file](#step-1--download-the-new-installer-values-file).
3. [Upgrade the management cluster](#step-2--upgrade-the-management-cluster).
4. [Upgrade spoke clusters](#step-3--upgrade-spoke-clusters), one by one.
5. [Upgrade imported clusters](#step-4--upgrade-imported-clusters), one by one.
6. [Update each ClusterSet](#step-5--update-the-clusterset) after all of its spokes are upgraded.
7. Run the [Post-checks](#post-checks).

---

## Prerequisites

- You can log in to [appscode.com](https://appscode.com) and switch to the organization that owns
  the installer.
- You are a site administrator of the KubeDB Platform.
- You have a working kubeconfig with cluster-admin access to the management cluster and to every
  imported and spoke cluster you plan to upgrade.
- You have a recent backup of the platform database (`ace-db`). The platform archives it
  continuously when backup is configured; confirm the latest backup succeeded before you start.

---

## Pre-checks

Complete every item before starting. Do not upgrade while any item fails — an upgrade on top
of an unhealthy cluster is much harder to troubleshoot.

- [ ] **Versions known.** Log in to [appscode.com](https://appscode.com), switch to your
  organization, open your installer, click **View Details**, and note the **current** and
  **target** versions. Read the target release's CHANGELOG.

  ![Installer details showing the current release and the available Upgrade action](../images/upgrade/installer-view-details.png)

- [ ] **Management cluster on the current version.** The `ace` HelmRelease chart version matches
  the current version you recorded. The installer release is named `akp-installer` or
  `ace-installer`, depending on your installation; only one of them should exist:
  ```bash
  helm list -A | grep -E 'akp-installer|ace-installer|opscenter-features'
  kubectl get hr ace -n kubeops -o jsonpath='{.spec.chart.spec.version}{"\n"}'
  ```
- [ ] **Spoke versions known.** On the management cluster, the `CURRENT VERSION` column shows the
  version each spoke is running. Note every spoke that is not on the current version:
  ```bash
  kubectl get managedclusterprofilebinding -A
  ```
  ```text
  NAMESPACE      NAME           STATUS   CURRENT VERSION   AGE
  ace-spoke      ace-spoke               v2026.10.30       4d21h
  remove-fix-1   remove-fix-1            v2026.10.30       88m
  ```
- [ ] **Tested on non-prod.** The same upgrade was applied to a QA / non-prod environment and
  passed the [Post-checks](#post-checks).
- [ ] **AppsCode notified.** At least 72 hours ahead, with the maintenance window and the
  clusters involved.
- [ ] **All HelmReleases Ready** on the management cluster and every spoke / imported cluster:
  ```bash
  # Prints nothing when every HelmRelease is Ready
  kubectl get helmreleases -A --no-headers | grep -v True
  ```
- [ ] **Flux controllers running.** Flux can run in any namespace, so select it by label:
  ```bash
  kubectl get deploy -A -l app.kubernetes.io/part-of=flux,control-plane=controller
  ```
  A cluster imported with Argo CD has no Flux controllers installed by the platform. Check FargoCD,
  which hands the HelmReleases to Argo CD, instead:
  ```bash
  kubectl get deploy fargocd -n kubeops
  ```
- [ ] **All spokes connected.** On the hub, every `ManagedCluster` shows `JOINED=True` and
  `AVAILABLE=True`:
  ```bash
  kubectl get managedclusters
  ```
  Remove or fix inactive clusters first (see
  [Removing an Inactive Cluster](../troubleshooting.md#removing-an-inactive-cluster)).
- [ ] **No cluster import or removal in progress.** Every cluster reports phase `Active`
  through the API (see [Using the API](#using-the-api)).

Keep a watch open during the upgrade:

```bash
kubectl get helmreleases -A -w
```

---

## Upgrade Flow

### Step 1 — Download the new installer values file

1. On the installer page at [appscode.com](https://appscode.com), click **Upgrade to <x.y.z>**,
   the target version.
2. Wait for the installer page to show the target version.
3. Click **Download** and save the values file.

![Installer version history showing the target release and the Download button](../images/upgrade/installer-download.png)

```bash
# Optional: inspect the downloaded values file before applying
cat ~/Downloads/<target-version>.values.yaml
```

> **Sign-in mode can change.** If your installer is older than `v2026.11.15`, has Gateway enabled,
> and its sign-in mode is empty or `v1_only`, upgrading it to `v2026.11.15` or later sets the mode
> to `dual`. Read [Sign-in Modes](../../../selfhost-setup/install/sign-in-modes.md) before you
> apply the new values file.

---

### Step 2 — Upgrade the management cluster

1. Log in to your self-hosted KubeDB Platform. If you are in the **Console UI**, switch to the
   **Platform UI**.
2. Open your organization and go to **Site Administration → ACE Upgrade**.
3. Click **Upgrade Version** and select the values file you downloaded in Step 1.
4. Click **Update Version**.

The page shows the current version and the version being installed. The platform starts a
Kubernetes Job that upgrades the installer release (`akp-installer` or `ace-installer`), which then
rolls the HelmReleases forward one by one.

```bash
# Monitor the upgrade job on the management cluster
kubectl get jobs -n ace -w

# Watch Helm releases roll forward
kubectl get helmreleases -A -w
```

> **Expected state:** The target-version row shows **Progressing** while its components reconcile.

#### Platform cache (Redis) upgrade

The job also upgrades `ace-cache`, the platform's Redis, to the version set in the installer values
(`7.2.17` by default). It creates a `RedisOpsRequest` named `ace-cache-upgrade-<suffix>` and waits up
to 30 minutes for it. The job skips this step when `ace-cache` does not exist, is already on that
version or a newer one, or the cluster has no `kubedb` feature.

```bash
kubectl get redis ace-cache -n ace
kubectl get redisopsrequest -n ace
```

The request must reach `Successful`. If it fails or times out, the upgrade stops and the `ace`
HelmRelease stays suspended, so the new platform version is not rolled out. Find the cause before
you retry:

```bash
kubectl describe redisopsrequest <name> -n ace
```

Later in the same job you may also see an `ace-cache-reconfigure-<suffix>` request. It updates the
Redis configuration, and the job waits for it in the same way.

The upgrade takes several minutes. Verify the management cluster when it finishes:

```bash
helm list -A | grep -E 'akp-installer|ace-installer|opscenter-features'
kubectl get hr -n kubeops
kubectl get hr ace -n kubeops -o jsonpath='{.spec.chart.spec.version}{"\n"}'
```

The management cluster is upgraded when the `ace` HelmRelease shows the target version and every
HelmRelease in `kubeops` reports `READY` as `True`.

---

### Step 3 — Upgrade spoke clusters

Spoke clusters are imported as **generic DBaaS** generally. Update them individually before
updating the cluster set. Repeat these steps for each spoke.

1. In the **Console**, go to your **organization** and open the **Hub Cluster**.
2. Go to the **KubeDB Platform / Hub UI**.
3. Select the ClusterSet the spoke was imported into, for example **Generic DBaaS**.
4. In the **Cluster list**, select the spoke cluster.

   ![ClusterSet page in the Hub UI with the spoke cluster in the cluster list](../images/upgrade/upgrade_1.png)

5. From the sidebar, open **Update ACE resources**.
6. On the **ACE version** page, click **Upgrade version**.

   ![Spoke ACE version page showing the current release as Outdated and the Upgrade version button](../images/upgrade/spoke-upgrade-version.png)

7. Confirm the target version in the dialog and click **Upgrade**.

   ![Spoke upgrade confirmation dialog showing the target version and the Upgrade button](../images/upgrade/upgrade_3.png)

The cluster set manifest (which holds metadata about all spoke clusters) updates almost
instantly. The underlying Helm releases take longer — wait for them to reconcile before moving on.

```bash
# On the management cluster: CURRENT VERSION shows the target version
kubectl get managedclusterprofilebinding -A

# On the spoke: watch the HelmReleases roll forward
kubectl get helmreleases -A -w --context <spoke-cluster-context>

# Wait for all pods to return to Running
kubectl get pods -A --context <spoke-cluster-context> | grep -vE 'Running|Completed'
```

The spoke is upgraded when `CURRENT VERSION` shows the target version and every HelmRelease on the
spoke is `Ready`.

---

### Step 4 — Upgrade imported clusters

Repeat these steps for each imported cluster.

1. In the **Console**, go to **Clusters** and select your imported cluster.
2. Go to **Settings**.
3. Open **Upgrade ACE Resources**.
4. Click **Update Version** and confirm with **Upgrade**.

<!-- SCREENSHOT: images/upgrade/imported-cluster-settings.png — imported cluster Settings page with the Update Version option -->

This path updates Helm releases directly (not via a cluster set), so progress is visible
immediately.

```bash
kubectl get helmreleases -A -w --context <imported-cluster-context>
kubectl get pods -A --context <imported-cluster-context> | grep -vE 'Running|Completed'
```

The cluster is upgraded when every HelmRelease is `Ready`, `opscenter-features` is on the target version, and
all pods are `Running` or `Completed`.

---

### Step 5 — Update the ClusterSet

Update a ClusterSet only after **every** cluster in it is on the target version. Repeat these
steps for each ClusterSet that has spokes, for example **Generic DBaaS** for database clusters and
**Observability Cluster** for a dedicated monitoring cluster (see
[Importing an Observability Cluster](../add-cluster/import-observability-cluster.md)).

1. In the **Hub UI**, open the ClusterSet, for example **Generic DBaaS** or
   **Observability Cluster**.
2. Under **All cluster overview**, the **Current version** still shows the old version.
3. Click **Update ClusterSet**, then **Update** to confirm.

The update also adds any default core feature the ClusterSet is missing. A ClusterSet created by an
older release may not list a core feature that was introduced later, such as `akp-crd-manager`, which
newer features depend on.

<!-- SCREENSHOT: images/upgrade/clusterset-update.png — ClusterSet page showing the old Current version and the Update ClusterSet button -->

Now, confirm cluster set version.
After the update, **Current version** shows the target version and no cluster is labelled
**unaligned**.

![ClusterSet All cluster overview after the update, showing the current version and every cluster on it](../images/upgrade/clusterset-updated.png)

---

### Step 6 — Verify

Run the [Post-checks](#post-checks).

---

## Post-checks

Run on the management cluster and on every spoke / imported cluster. The upgrade is complete
only when every item passes.

- [ ] **All HelmReleases Ready:**
  ```bash
  # Prints nothing when every HelmRelease is Ready
  kubectl get helmreleases -A --no-headers | grep -v True
  ```
- [ ] **Platform HelmReleases on the target version.** `ace` (management cluster) and
  `opscenter-features` show the target version. Product and third-party charts, such as
  `kubedb` and `cert-manager`, have their own versions:
  ```bash
  kubectl get helmreleases -A \
    -o custom-columns=NAMESPACE:.metadata.namespace,NAME:.metadata.name,REVISION:.status.lastAttemptedRevision
  ```
- [ ] **No Helm release stuck in a pending state:**
  ```bash
  # Prints nothing when every release is deployed
  helm list -A --all --no-headers | grep -v deployed
  ```
- [ ] **All pods healthy:**
  ```bash
  kubectl get pods -A --no-headers | grep -vE 'Running|Completed'
  ```
- [ ] **All spokes connected.** On the hub, every `ManagedCluster` shows `JOINED=True` and
  `AVAILABLE=True`:
  ```bash
  kubectl get managedclusters
  ```
- [ ] **Every spoke on the target version** in the `CURRENT VERSION` column of
  `kubectl get managedclusterprofilebinding -A`.
- [ ] **Cluster set updated** (Step 5) and no longer shown as unaligned.
- [ ] **Every cluster `Active`** through the API (see [Using the API](#using-the-api); not
  available in `v2_only`).
- [ ] **Databases reachable** and reporting `Ready` in the Console.

If any check fails, see [Troubleshooting](../troubleshooting.md).

---

## Using the API

The same checks can be scripted against the
[Clusters (v2) API](../../../api/cluster-management-v2/clusters.md). Paths are relative to
`https://<akp-host>/api/v1`; send `Authorization: token <YOUR_TOKEN>`.

> These routes are served in the `v1_only` and `dual` [sign-in modes](../../../selfhost-setup/install/sign-in-modes.md).
> In `v2_only`, the default for new installers, they return `404`; use the Console or `kubectl` instead.

| Purpose | Call |
|---|---|
| List clusters | `GET /clustersv2/{owner}` |
| Status of one cluster | `GET /clustersv2/{owner}/{cluster}/status` |
| Import a cluster | `POST /clustersv2/{owner}/import` |
| Remove a cluster | `POST /clustersv2/{owner}/{cluster}/remove` |
| Force a reconcile of a feature's HelmReleases | `POST /clustersv2/{owner}/{cluster}/reconcile?features=<feature>` |

Check the phase of every cluster:

```bash
api=https://<akp-host>/api/v1/clustersv2/<owner>
for c in $(curl -s -H "Authorization: token $TOKEN" "$api" | jq -r '.[].name'); do
  curl -s -H "Authorization: token $TOKEN" "$api/$c/status" \
    | jq -r '"\(.name)\t\(.status.response.phase)"'
done
```

`Active` means healthy. `Inactive` means the platform cannot reach the cluster (see
[Removing an Inactive Cluster](../troubleshooting.md#removing-an-inactive-cluster)).

`remove` is asynchronous: call it once and poll `status`. See
[Removing through the API](../troubleshooting.md#removing-through-the-api).

To trigger and track the management-cluster upgrade itself through the API, see the
[Platform Upgrade API](../../../api/ace-upgrade/overview.md).

---

## Lessons Learned

| Observation | Takeaway |
|---|---|
| One Helm release failed to update via the job | It had already reconciled from the cluster side — not always an error |
| Cluster set update is near-instant | It only patches a manifest, not the releases themselves — releases follow async |
| Search manager self-updated | Some components pull their version from the cluster operator, not the installer job |
| Upgrade order matters | Always update individual clusters **before** the cluster set |
| Ports need time after upgrade | Wait for all pods to reach `Running` before declaring success |

---

## Quick Reference

```
appscode.com → Installer → Upgrade → Download values file
       ↓
Platform UI → Site Administration → ACE Upgrade → Update Version  (management cluster)
       ↓
Hub UI → ClusterSet → Spoke → Update ACE resources                (each spoke)
       ↓
Console → Clusters → Imported Cluster → Settings → Upgrade ACE Resources  (each imported cluster)
       ↓
Hub UI → ClusterSet → Update ClusterSet                           (each ClusterSet)
       ↓
Post-checks
```

Plan a maintenance window for the management cluster. The upgrade updates the platform's own
database and cache when they need a newer version, and restarts the platform API, so the UI and API
can be briefly unavailable.

---

## Video Walkthrough

<iframe width="1900" height="869" src="https://www.youtube.com/embed/99_8acxcr-s" title="6. Upgrade procedure" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

---

## Related

- [Troubleshooting](../troubleshooting.md) — stuck reconciliation, failed HelmReleases, spoke and
  ClusterSet issues, removing clusters.
- [Site Administration: KubeDB Platform Upgrade](../../account-management/site-administration/ace-upgrade.md)
- [Upgrade Spoke](../hub-ui/upgrade.md) — upgrade a single spoke from the Hub UI.
- [Cluster & Clusterset](../hub-ui/cluster-and-clusterset.md) — how ClusterSets group spokes.
- [Platform Upgrade API](../../../api/ace-upgrade/overview.md) — trigger and track upgrades through the API.
