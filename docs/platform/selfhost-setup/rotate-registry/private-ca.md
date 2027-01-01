---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-private-ca
    name: Private CA
    parent: selfhost-setup-rotate-registry
    weight: 30
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Registry with Your Own CA

With `KUBECONFIG` pointing to the hub, save the CA the platform trusts now:

```bash
source vars.sh
[ -s registry-ca.crt ] || helm get values $INSTALLER -n kubeops -o json | jq -r '.registry.certs["ca.crt"] // empty' > registry-ca.crt
grep -c 'BEGIN CERTIFICATE' registry-ca.crt   # 0 means the platform has no CA set: this page does not apply
```

In `vars.sh`, set `export REG_FLAGS="--ca-file $PWD/registry-ca.crt"`, then run `source vars.sh`.

## New CA only

Skip this section if the CA stays the same. The old name must keep the certificate from the old CA until the end, and only the new name uses the new CA. Put the new CA certificate in `new-ca.crt`, and build a file with both:

```bash
[ -e old-ca.crt ] || cp registry-ca.crt old-ca.crt
[ -s new-ca.crt ] && cat old-ca.crt new-ca.crt > registry-ca.crt
grep -c 'BEGIN CERTIFICATE' old-ca.crt registry-ca.crt   # the second number must be larger
```

## Nodes

On every node of every cluster, copy `registry-ca.crt` to the CA path you use today, and add both names with the new login. For K3s, in `/etc/rancher/k3s/registries.yaml`, keeping your other settings (point any `mirrors` entries to the new name):

```yaml
configs:
  old-registry.example.com:
    auth: {username: 'new-user', password: 'new-password'}
    tls: {ca_file: /etc/rancher/k3s/reg-ca.crt}
  new-registry.example.com:
    auth: {username: 'new-user', password: 'new-password'}
    tls: {ca_file: /etc/rancher/k3s/reg-ca.crt}
```

Also update whatever sets up **new** nodes (node group templates, Cluster API, cloud-init, scripts).

Restart one node at a time (`systemctl restart k3s`, or `k3s-agent`) and test a pull before the next one:

```bash
crictl pull new-registry.example.com/some/image:tag
```

For other Kubernetes distributions, make the same change in the containerd registry settings.

## Give the platform the new CA

Only for a new CA, and **before** you change the address:

1. On **every** cluster, run the [chart check](../every-cluster/#check-the-charts). Continue only when it passes, because the next step downloads the installer from the new name.
2. In `installer-values.yaml`, set `registry.certs."ca.crt"` to the content of `registry-ca.crt`. On the hub:

   ```bash
   source vars.sh; source registry.sh
   registry_diff
   ```

   Only the CA may differ. If anything else does, **stop**. Otherwise run `registry_upgrade`.
3. Replace the CA on the hub, spoke and imported clusters. Spoke and imported clusters report an unknown resource type for the profile lines; that is expected.

   ```bash
   source vars.sh; source registry.sh
   for target in "helmreleases.helm.toolkit.fluxcd.io values" \
     "managedclustersetprofiles.profile.k8s.appscode.com features" \
     "managedclusterprofilebindings.profile.k8s.appscode.com features"; do
     registry_replace $target "$(cat old-ca.crt)" "$(cat registry-ca.crt)"
   done
   ```

4. On every imported cluster, update the CA secret of the chart repository:

   ```bash
   cs=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.certSecretRef.name}')
   kubectl create secret generic "$cs" -n kubeops --from-file=ca.crt=registry-ca.crt \
     --dry-run=client -o yaml | kubectl apply -f -
   ```

5. Wait until every release on every cluster is ready:

   ```bash
   kubectl get helmreleases,helmrepositories -A
   ```

Next: [Check charts and update pull secrets](../every-cluster/).
