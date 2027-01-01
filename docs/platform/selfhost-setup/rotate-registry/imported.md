---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-imported
    name: Imported Clusters
    parent: selfhost-setup-rotate-registry
    weight: 80
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Update Imported Clusters

A directly imported cluster keeps the settings it got at import. The hub does not update them. On each one:

```bash
source vars.sh; source registry.sh
secret=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.secretRef.name}')
secret=${secret:-registry-login}
kubectl create secret generic "$secret" -n kubeops \
  --from-literal=username="$NEW_USER" --from-literal=password="$NEW_PASS" \
  --dry-run=client -o yaml | kubectl apply -f -
# Link the login before you change the URL, or the releases cannot be updated.
kubectl patch helmrepository bootstrap -n kubeops --type merge -p "{\"spec\":{\"secretRef\":{\"name\":\"$secret\"}}}"
registry_replace helmrepositories.source.toolkit.fluxcd.io url "$OLD" "$NEW"
registry_replace helmreleases.helm.toolkit.fluxcd.io values "$OLD" "$NEW"
registry_login helmreleases.helm.toolkit.fluxcd.io values
```

Next: [Finish](../finish/).
