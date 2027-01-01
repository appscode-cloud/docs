---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: cluster-management-add-argocd
    name: Import with Argo CD
    parent: cluster-management-add
    weight: 30
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---

# Importing a Cluster with Argo CD

The platform installs its features on a cluster through a GitOps engine. The default engine is FluxCD. If your team runs Argo CD, you can choose it instead while importing the cluster. The features then appear in Argo CD as Applications.

When you choose Argo CD:

- The import does not install FluxCD on the cluster.
- The import installs **FargoCD**, a small AppsCode operator that turns each feature into an Argo CD Application.

> **Note:** This choice applies to clusters the platform can reach directly. A cluster imported with the **Private** option connects through a hub, and the choice made in the GitOps step is not applied to it.

## Choose an Option

You choose the engine in the **Configure GitOps** step, under **GitOps Configuration**.

| Option | Where Argo CD runs | Use it when |
|---|---|---|
| **Standalone Argo CD** | On the cluster you import | Each cluster should have its own Argo CD |
| **Standalone Argo CD**, with the principal switch on | On the cluster you import, which other clusters can then join | You are setting up the central Argo CD for a group of clusters |
| **Use existing Argo CD** > **Central Argo CD Cluster** | The Argo CD server runs on a central cluster you already imported | You want one Argo CD to show many clusters |
| **Use existing Argo CD** > **Paste a kubeconfig** | On an Argo CD you already run | You manage your own Argo CD and want to keep using it |
| **Use FluxCD** | Not used | You do not need Argo CD |

## Import the Cluster

1. Start the import as usual. See [Adding a Cluster](../overview.md).
2. Fill in **Cluster Basic Info** and click **Next**.
3. Under **GitOps Configuration**, choose an option and fill in its inputs, described below.
4. Click **Next**, select the cluster profile and features, and start the import.

### Standalone Argo CD

The cluster gets its own Argo CD. There is nothing else to fill in.

If a running Argo CD server named `argocd-server` is found in the `argocd` namespace, the import uses it. Otherwise it installs Argo CD in that namespace. If your Argo CD runs in a different namespace, use **Paste a kubeconfig** instead.

### Standalone Argo CD as a Central Cluster

A central cluster runs the Argo CD server plus a **principal**, the service that other clusters connect to. Set this up first if you plan to use **Central Argo CD Cluster** for other clusters.

1. Choose **Standalone Argo CD**.
2. Turn on **Deploy Argo CD server + argocd-agent principal on this cluster**.
3. Choose how other clusters reach the principal:
   - **LoadBalancer** (default): the cluster must be able to give a Service an external address.
   - **NodePort**: use this if the load balancer ports are already taken. The other clusters must be able to reach the node on the assigned port.

The import installs cert-manager if it is not already running, because the principal uses it to issue certificates. The import fails if the principal does not get a reachable address within 10 minutes.

### Central Argo CD Cluster

The cluster joins a central cluster you already imported. It runs a small Argo CD without a server or UI, plus an agent that connects to the principal. You view its Applications in the central Argo CD.

| Input | Required | Description |
|---|---|---|
| **Central Argo CD Cluster** | Yes | The central cluster to join |

The list shows only clusters that are active, that you can access, and whose principal is ready. If yours is missing, check the cluster and refresh the list. The new cluster must be able to reach the principal's address.

### Paste a Kubeconfig

The platform registers the cluster in an Argo CD you already run, without an agent.

| Input | Required | Description |
|---|---|---|
| **Kubeconfig** | Yes | Kubeconfig of the cluster where your Argo CD runs |
| **Cluster name in Argo CD** | No | The name this cluster has, or will have, in Argo CD. Defaults to the cluster's name in the platform |
| **Argo CD namespace** | No | Found automatically from the Argo CD server's Service if left empty |

Before you start, check that:

- The kubeconfig can read and create Secrets, ServiceAccounts, Roles and RoleBindings in the Argo CD namespace. To find the namespace automatically, it must also be able to list Services in all namespaces.
- Your Argo CD can reach the API server of the cluster you are importing.
- The platform and the cluster you are importing can both reach the API server of the cluster where Argo CD runs.

During the import, the platform creates an `argocd-manager` ServiceAccount with full access on the imported cluster, so that Argo CD can deploy to it. On the Argo CD side, it creates a `fargocd-manager` ServiceAccount that can manage only Applications and AppProjects in the Argo CD namespace. The imported cluster receives the credentials of `fargocd-manager`, not the kubeconfig you pasted.

#### Set the Right Cluster Name

Argo CD may already know the cluster, for example because you ran `argocd cluster add`. What you enter in **Cluster name in Argo CD** then matters:

| Situation | What to enter |
|---|---|
| The cluster is not registered in Argo CD | Leave it empty, or enter a name no other cluster uses there |
| The cluster is already registered in Argo CD | The exact name shown in Argo CD. The existing registration is reused |
| Argo CD runs on the same cluster you are importing | `in-cluster` |

If the cluster's API server is already registered under another name, the import fails with an error like this:

```
server "https://10.0.0.10:6443" is already registered on the existing Argo CD as "prod-eu" ...; set the Argo CD cluster name to "prod-eu" to reuse it
```

Start the import again with the name from the error message.

> **Warning:** Do not enter a name that belongs to a different cluster in Argo CD. The import would reuse that registration, and the features would be deployed to the wrong cluster.

To see the registered names, run `argocd cluster list`.

## OpenShift Clusters

You choose the same options on OpenShift. The import detects OpenShift and adjusts the installation:

- **OpenShift Adapter** is installed automatically. You do not need to select it.
- When the import installs Argo CD with **Standalone Argo CD**, it turns on Argo CD's OpenShift support.
- The Argo CD principal and agent run with the user ID that OpenShift assigns to the `argocd` namespace, so they work with the default restricted security policy.
