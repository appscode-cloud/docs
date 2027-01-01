---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-finish
    name: Finish
    parent: selfhost-setup-rotate-registry
    weight: 90
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Finish or Roll Back

## Restart databases

Running database pods keep the old address until they restart. Check that no PetSet still has it:

```bash
source vars.sh; source registry.sh
kubectl get petsets.apps.k8s.appscode.com -A -o json | jq -r --arg s "$OLD" '
  .items[] | select([.spec.template.spec | (.containers + (.initContainers // []))[] | (.image // "") | contains($s)] | any)
  | "\(.metadata.namespace)/\(.metadata.name)"'
```

If one is listed, check `kubectl logs -n kubedb kubedb-kubedb-provisioner-0`. Then send each database a `Restart` ops request of its kind, one at a time:

```yaml
apiVersion: ops.kubedb.com/v1alpha1
kind: PostgresOpsRequest
metadata:
  name: restart-my-db
  namespace: demo
spec:
  type: Restart
  databaseRef:
    name: my-db
```

A single-replica database is down while it restarts. On the hub, this includes the platform's own databases in `ace`.

## Check before you remove anything

On every cluster:

```bash
registry_find "$OLD"
registry_find "$OLD_PASS"
kubectl get pods -A --field-selector=status.phase!=Succeeded -o json | jq -r '.items[] | "\(.metadata.namespace)/\(.metadata.name)" as $pod
  | .spec | (.containers + (.initContainers // []))[] | "\($pod) \(.image // "")"' | grep -F "$OLD"
```

Only the pull secrets should be listed, because they hold both names. Skip the checks for a value that did not change. **Do not continue while anything else is listed.** A running old image is usually a database that is not restarted yet.

Then make Flux download every chart again:

```bash
downloads() {
  kubectl get helmcharts.source.toolkit.fluxcd.io -A -o json |
    jq -c '[.items[] | {key: "\(.metadata.namespace)/\(.metadata.name)", value: .status.artifact.lastUpdateTime}] | from_entries'
}
before=$(downloads)
kubectl rollout restart deployment/source-controller -n flux-system
kubectl rollout status deployment/source-controller -n flux-system
downloads | jq -r --argjson b "$before" 'to_entries[] | select(.value == $b[.key]) | .key'
```

Repeat the last line until it prints nothing. The registry log should then show no request for the old name or login.

## Remove the old name and login

- **Only the password changed:** remove only the old login (first half of step 1), then do step 4. The name is still in use.
- **Only the address changed:** keep the login, and remove only the old name.

1. Remove the old login and then the old DNS name from the registry.
2. Remove the old entry from `registries.yaml` on every node, one node at a time.
3. On every cluster: `registry_forget_server regcred`.
4. Repeat the chart download above, and pull one image on every node.

Keep the updated `installer-values.yaml` for the next platform upgrade.

## Roll back

Possible only while the old name and login still work.

1. In `vars.sh`, swap the old and new values, and put the old name in `CHARTS`. Load it again.
2. If the new login was the problem, put the old login back in the node settings and pull secrets.
3. Follow the Hub, Spoke and Imported pages again, then restart the databases and run the checks. Edit your current `installer-values.yaml`, not the `.bak` file.

## Not covered

- Images that the Kubernetes distribution or a chart default pulls from a public registry.
- Images published again under the same tag.
- Changing between a public CA, your own CA and no CA, or a new CA without a new address.
- Removing the old CA from the bundle. It stays trusted.
- Client certificates, and Argo CD installations.
