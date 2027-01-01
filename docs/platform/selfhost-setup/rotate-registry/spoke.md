---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-spoke
    name: Spoke Clusters
    parent: selfhost-setup-rotate-registry
    weight: 70
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Update Spoke Clusters

The hub sends most settings to its spoke clusters. On each spoke, wait until these show the new address and login:

```bash
kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.url}'
kubectl get helmrelease kubedb -n kubeops -o yaml
```

Then update what the hub does not send, such as the `cluster-manager-spoke` release:

```bash
source vars.sh; source registry.sh
registry_replace helmreleases.helm.toolkit.fluxcd.io values "$OLD" "$NEW"
registry_login helmreleases.helm.toolkit.fluxcd.io values
```

Next: [Imported clusters](../imported/).
