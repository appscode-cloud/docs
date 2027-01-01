---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-every-cluster
    name: Every Cluster
    parent: selfhost-setup-rotate-registry
    weight: 50
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Check Charts and Update Pull Secrets

Do both on **every** cluster before you change the hub.

## Check the charts

Flux downloads charts again during the change. If the new name serves different content under the same version, the platform is upgraded by accident.

```bash
source vars.sh; source registry.sh
registry_charts
```

It should print only `compared N charts`. Copy any `MISSING` or `DIFFERENT` platform chart from the old registry, and run it again.

## Update the pull secrets

Use the secret name from `registry.imagePullSecrets` (`regcred` here):

```bash
registry_pull_secret regcred
kubectl get statefulset -n kubedb kubedb-kubedb-provisioner -o yaml | grep image-pull-secrets
```

If the second command prints nothing, KubeDB cannot log in to the registry and stops managing databases. Set the secret:

- **Hub and imported clusters:**

  ```bash
  kubectl patch helmrelease kubedb -n kubeops --type merge \
    -p '{"spec":{"values":{"global":{"imagePullSecrets":[{"name":"regcred"}]}}}}'
  ```

- **Spoke clusters** (run on the hub; profiles that already list a secret are left alone):

  ```bash
  sets=managedclustersetprofiles.profile.k8s.appscode.com
  for p in $(kubectl get $sets -o json | jq -r '.items[] | select(.spec.features.kubedb)
      | select((.spec.features.kubedb.values.global.imagePullSecrets // []) | length == 0) | .metadata.name'); do
    kubectl patch $sets "$p" --type merge \
      -p '{"spec":{"features":{"kubedb":{"values":{"global":{"imagePullSecrets":[{"name":"regcred"}]}}}}}}'
  done
  ```

- Add `regcred` to `registry.imagePullSecrets` in `installer-values.yaml`, for clusters you import later.

Next: [Hub cluster](../hub/).
