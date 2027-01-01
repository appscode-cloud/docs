---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: cluster-management-add-overview
    name: Overview
    parent: cluster-management-add
    weight: 1
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---

# Adding a Cluster to Platform Console

Adding a Kubernetes cluster to the Platform Console takes two steps:

## Step 1: Select the Cluster

- **Vendor-Managed:** [Import Vendor Managed Clusters](../import-vendor-managed.md)
- **Rancher-Managed:** [Import Rancher Managed Clusters](../import-rancher-cluster.md)
- **Self-Managed:** [Import Self-Managed Clusters](../self-managed/import-self-managed.md)

## Step 2: Customize Features

Choose the features to install during import. The selected features are deployed into the cluster as part of the import process.

## FluxCD and Argo CD

The platform deploys features through FluxCD by default:

- If FluxCD is not on the cluster, the import installs it.
- If FluxCD is already running, in any namespace, the import uses it. Make sure it is healthy first: the import does not repair a FluxCD that you installed yourself, and can fail later if it is not ready.

To deploy features with Argo CD instead, see [Import with Argo CD](../import-with-argocd.md). The import does not install FluxCD on those clusters.

## Private Image Registries

This applies only if your platform installation is configured with image pull secrets for a private registry. See [Registry](../../../../selfhost-setup/install/common-config/#registry).

In that case, the import creates those pull secrets in the `kubedb` and `kubevault` namespaces of the imported cluster, and creates the namespaces if needed. You do not have to create them yourself. The secrets are not created on the cluster that runs the platform; its administrator creates them during installation.

The registry username and password must also be set in the platform installation. If either is missing, the import fails with an error that says `registry.credentials username/password is missing`. For a cluster that joins through a hub, the import can continue without the secrets, and pods that need the private registry then fail to pull their images.
