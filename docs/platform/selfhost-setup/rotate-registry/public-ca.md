---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-public-ca
    name: Public CA
    parent: selfhost-setup-rotate-registry
    weight: 20
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Registry with a Public CA Certificate

Leave `REG_FLAGS` empty in `vars.sh`.

## Nodes

On every node of every cluster, add both names with the new login. For K3s, in `/etc/rancher/k3s/registries.yaml`, keeping your other settings (point any `mirrors` entries to the new name):

```yaml
configs:
  old-registry.example.com:
    auth: {username: 'new-user', password: 'new-password'}
  new-registry.example.com:
    auth: {username: 'new-user', password: 'new-password'}
```

Also update whatever sets up **new** nodes (node group templates, Cluster API, cloud-init, scripts).

Restart one node at a time (`systemctl restart k3s`, or `k3s-agent`) and test a pull before the next one:

```bash
crictl pull new-registry.example.com/some/image:tag
```

For other Kubernetes distributions, make the same change in the containerd registry settings.

Next: [Check charts and update pull secrets](../every-cluster/).
