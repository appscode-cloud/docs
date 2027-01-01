---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: cluster-management-add-importprivatecluster
    name: Import Private Clusters
    parent: cluster-management-add-selfmanaged
    weight: 40
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---


# Adding a Private Self-Managed Cluster to Platform Console

1. Go to the [Platform Console](https://console.appscode.com/) and click `Add Cluster`.

### Select Cluster Type

2. In the **Self managed** section, choose **Private**. This option is available in organizations only. The cluster connects through one of your hub clusters.

### Name the Cluster and Pick Its Hub

3. Under **Cluster Basic Info**, enter the **Cluster Display Name** and **Cluster Name**, select the **Hub**, and click **Next**. If the **Hub** list is empty, enable the **MultiCluster Hub** feature set on one of your clusters, then refresh the list.

### Customize Features

4. In the **Configure GitOps** step, click **Next**. The choice made here is not applied to private clusters.
5. Select a cluster profile and features, and click **Next**.

### Run the Import Command

6. Copy the generated command and run it against your cluster to complete the import. The task logs on the same page show the progress.

### Licenses for Offline Installations

If your platform is an offline (air-gapped) installation, it cannot fetch licenses by itself, so you paste them during import. The license fields appear under **Cluster Basic Info** when you import a cluster with its kubeconfig. They do not appear when you choose **Private** and connect through a hub. If the platform can reach the cluster's API server, use the [kubeconfig import](../import-public.md).

| Field | Required | Description |
|---|---|---|
| **KubeDB License** | Yes | The license issued for this cluster |
| **Config Syncer License (optional)** | No | Needed only if you use the Config Syncer feature. The KubeDB license does not cover it |

Each license must be currently valid and issued for this cluster's ID. To get the ID, run:

```bash
kubectl get ns kube-system -o=jsonpath='{.metadata.uid}'
```

If a license is expired, belongs to another cluster, or the Config Syncer license does not include Config Syncer, the import is rejected with a message that gives the reason.

### Explore

7. Once imported, explore the cluster in the Platform Console.

