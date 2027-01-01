---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-hub
    name: Hub Cluster
    parent: selfhost-setup-rotate-registry
    weight: 60
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Update the Hub Cluster

Run with `KUBECONFIG` pointing to the hub.

## 1. Edit the installer values

```bash
source vars.sh; source registry.sh
sed -i "s|$OLD|$NEW|g" installer-values.yaml
```

Set the new login under `registry.credentials`. Also update `regcache` and `options` if they hold the old login or address.

## 2. Upgrade the installer

Keep the same chart version. Check the difference first:

```bash
registry_diff
```

Only addresses, logins, CA and pull secrets may differ. If anything else differs, such as a chart version, **stop**: the chart under this version has changed. Otherwise:

```bash
registry_upgrade
```

## 3. Update releases and cluster profiles

These keep their own copy of the settings:

```bash
for target in "helmreleases.helm.toolkit.fluxcd.io values" \
  "managedclustersetprofiles.profile.k8s.appscode.com features" \
  "managedclusterprofilebindings.profile.k8s.appscode.com features"; do
  registry_replace $target "$OLD" "$NEW"
  registry_login $target
done
```

Do not edit a `HelmRepository` on the hub by hand. The platform updates it.

## 4. Wait

This can take 10 minutes or more:

```bash
kubectl get helmreleases,helmrepositories -A
kubectl get pods -A | grep -vE 'Running|Completed'
```

## Offline installations only

The `acaas` release needs its own upgrade:

```bash
[ -e acaas-values.yaml ] || helm get values acaas -n ace -o yaml > acaas-values.yaml
```

Change the address and login in `acaas-values.yaml`, then:

```bash
acaas=$(helm list -n ace -f '^acaas$' -o json | jq -r '.[0].chart' | sed 's/^acaas-//')
helm upgrade acaas $CHARTS/acaas --version "$acaas" -n ace -f acaas-values.yaml \
  --username "$NEW_USER" --password "$NEW_PASS" $REG_FLAGS
```

Next: [Spoke clusters](../spoke/).
