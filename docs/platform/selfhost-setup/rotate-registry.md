---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: selfhost-setup-rotate-registry
    name: Rotate Registry
    parent: selfhost-setup
    weight: 15
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Change the Private Registry Address and Login

This guide moves a running KubeDB Platform from one private registry address and login to another, on the platform (hub) cluster and on every cluster connected to it. There is no single command for this: the settings are stored in several places.

These steps were tested on K3s clusters: one hub, two spoke clusters and one imported cluster. Expect platform pods to restart several times while you work.

## Add first, remove last

Keep the old address and login working until the very end. Before you start, make sure that:

- the registry answers on both the old and the new DNS name, with the same images and charts;
- it accepts both the old and the new login on both names;
- its certificate is valid for the new name.

With this in place, a cluster that is only half updated can still pull, so you can change the address and the login in one pass. Without it, expect image and chart pulls to fail while you work.

Neither name may contain the other. For example, you cannot change `registry.example.com` to `new.registry.example.com` with these commands.

## Before you begin

You need `bash`, `kubectl`, `helm`, `jq` 1.6 or newer, an admin kubeconfig for every cluster, and root access to every node.

Set the names used in the commands below, with `KUBECONFIG` pointing to the hub:

```bash
export OLD=old-registry.example.com NEW=new-registry.example.com
export OLD_USER='old-user' OLD_PASS='old-password'
export NEW_USER='new-user' NEW_PASS='new-password'

export INSTALLER=$(helm list -n kubeops -q | grep -E '^(ace|akp)-installer$')
export VERSION=$(helm list -n kubeops -f "^$INSTALLER\$" -o json | jq -r '.[0].chart' | sed "s/^$INSTALLER-//")
export CHARTS=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.url}' | sed "s|$OLD|$NEW|")
echo "$INSTALLER $VERSION $CHARTS"
```

Save the values the platform was installed with, and keep a backup. Both files contain the registry password, so store them safely.

```bash
helm get values $INSTALLER -n kubeops -o yaml > installer-values.yaml
cp installer-values.yaml installer-values.yaml.bak
```

## Helper functions

Save this as `registry.sh` and load it with `source registry.sh`. Each function works on the cluster that `KUBECONFIG` points to.

```bash
registry_resources() {
  printf '%s\n' \
    helmreleases.helm.toolkit.fluxcd.io helmrepositories.source.toolkit.fluxcd.io \
    secrets configmaps deployments.apps statefulsets.apps daemonsets.apps cronjobs.batch \
    petsets.apps.k8s.appscode.com features.ui.k8s.appscode.com clusterchartpresets.charts.x-helm.dev \
    functions.addons.kubestash.com \
    manifestworkreplicasets.work.open-cluster-management.io manifestworks.work.open-cluster-management.io \
    managedclusterprofilebindings.profile.k8s.appscode.com managedclustersetprofiles.profile.k8s.appscode.com \
    addontemplates.addon.open-cluster-management.io addondeploymentconfigs.addon.open-cluster-management.io \
    klusterlets.operator.open-cluster-management.io clustermanagers.operator.open-cluster-management.io
  kubectl api-resources --api-group=catalog.kubedb.com -o name
  kubectl api-resources --api-group=catalog.kubevault.com -o name
}

# registry_find STRING: list every object that still contains STRING (Secrets are decoded).
registry_find() {
  local r known rc=0
  [ -n "$1" ] || { echo "registry_find: nothing to search for" >&2; return 1; }
  known=$(kubectl api-resources -o name) || { echo "registry_find: cannot list resource types" >&2; return 1; }
  for r in $(registry_resources); do
    grep -qxF "$r" <<<"$known" || continue # not installed on this cluster
    kubectl get "$r" -A -o json | jq -r --arg s "$1" '
      .items[]
      | select(.type != "helm.sh/release.v1")
      | (if .kind == "Secret" then (.data // {} | map_values(try @base64d catch "")) else {} end) as $decoded
      | select([del(.metadata, .status), $decoded | .. | strings | contains($s)] | any)
      | "\(.kind) \(.metadata.namespace // "-")/\(.metadata.name)"'
    [ "${PIPESTATUS[0]}" = 0 ] || { echo "registry_find: could not read $r" >&2; rc=1; }
  done
  return $rc
}

# registry_patch RESOURCE: apply the JSON patches that the two functions below produce.
registry_patch() {
  local tmp row ns rc=0
  tmp=$(mktemp)
  while IFS= read -r row; do
    jq .patch <<<"$row" >"$tmp"
    ns=$(jq -r .ns <<<"$row")
    kubectl patch "$1" "$(jq -r .name <<<"$row")" ${ns:+-n "$ns"} --type json --patch-file "$tmp" </dev/null || rc=1
  done
  rm -f "$tmp"
  return $rc
}

# registry_replace RESOURCE FIELD FROM TO: replace FROM with TO inside .spec.FIELD of every object.
registry_replace() {
  [ -n "$3" ] && [ -n "$4" ] || { echo "registry_replace: FROM and TO must not be empty" >&2; return 1; }
  kubectl get "$1" -A -o json | jq -c --arg k "$2" --arg f "$3" --arg t "$4" '
    .items[]
    | .spec[$k] as $old | select($old != null)
    | ($old | walk(if type != "string" or (($t | contains($f)) and contains($t)) then . else split($f) | join($t) end)) as $new
    | select($new != $old)
    | {ns: (.metadata.namespace // ""), name: .metadata.name, patch: [{op: "replace", path: "/spec/\($k)", value: $new}]}' |
    registry_patch "$1"
}

# registry_login RESOURCE FIELD OLDUSER OLDPASS NEWUSER NEWPASS: replace a username/password pair inside .spec.FIELD.
registry_login() {
  [ -n "$3" ] && [ -n "$4" ] && [ -n "$5" ] && [ -n "$6" ] ||
    { echo "registry_login: users and passwords must not be empty" >&2; return 1; }
  kubectl get "$1" -A -o json | jq -c --arg k "$2" --arg ou "$3" --arg op "$4" --arg nu "$5" --arg np "$6" '
    .items[]
    | .spec[$k] as $old | select($old != null)
    | ($old | walk(if type == "object" and .username == $ou and .password == $op
                   then .username = $nu | .password = $np else . end)) as $new
    | select($new != $old)
    | {ns: (.metadata.namespace // ""), name: .metadata.name, patch: [{op: "replace", path: "/spec/\($k)", value: $new}]}' |
    registry_patch "$1"
}

# registry_pull_secret NAME USER PASSWORD SERVER...: write one image pull secret that covers every SERVER.
# It replaces the secret, so add back any other registry that the secret listed.
registry_pull_secret() {
  local name=$1 user=$2 pass=$3 ns cfg
  [ -n "$name" ] && [ -n "$user" ] && [ -n "$pass" ] && [ -n "$4" ] ||
    { echo "registry_pull_secret: NAME USER PASSWORD SERVER... are required" >&2; return 1; }
  shift 3
  cfg=$(jq -nc --arg u "$user" --arg p "$pass" \
    '{auths: ([$ARGS.positional[] | {(.): {username: $u, password: $p, auth: ("\($u):\($p)" | @base64)}}] | add)}' \
    --args "$@")
  for ns in kubedb kubevault; do
    kubectl get namespace "$ns" >/dev/null 2>&1 || continue
    kubectl create secret generic "$name" -n "$ns" --type=kubernetes.io/dockerconfigjson \
      --from-literal=.dockerconfigjson="$cfg" --dry-run=client -o yaml | kubectl apply -f -
  done
}

# registry_charts URL USER PASSWORD [CA_FILE]: compare the charts this cluster runs with what URL serves.
registry_charts() {
  local chart version digest dir got
  [ -n "$1" ] || { echo "registry_charts: no chart URL" >&2; return 1; }
  kubectl get helmcharts.source.toolkit.fluxcd.io -A -o json |
    jq -r '.items[] | select(.status.artifact) | "\(.spec.chart) \(.status.artifact.revision) \(.status.artifact.digest)"' |
    sort -u |
    while read -r chart version digest; do
      dir=$(mktemp -d)
      if helm pull "$1/$chart" --version "${version%%+*}" ${2:+--username "$2" --password "$3"} ${4:+--ca-file "$4"} -d "$dir" >/dev/null 2>&1 </dev/null; then
        got=sha256:$(sha256sum "$dir"/*.tgz | cut -d' ' -f1)
        [ "$got" = "$digest" ] || echo "DIFFERENT $chart $version"
      else
        echo "MISSING $chart $version"
      fi
      rm -rf "$dir"
    done
}
```

## Check that the new address serves the same charts

Flux downloads every chart again when the address changes. If the new address serves different content under a version number that you run now, for example because the version was published again, the platform is upgraded while you only meant to move it. Run this on every cluster before you change anything:

```bash
source registry.sh
registry_charts "$CHARTS" "$NEW_USER" "$NEW_PASS" registry-ca.crt
```

Leave out the last argument if the certificate is signed by a public CA. The command should print nothing. Fix every `MISSING` or `DIFFERENT` chart in the new registry, for example by copying it from the old one, before you continue.

## Step 1: Prepare every node

On every node of every cluster, add the new name and use the new login for both names. For K3s, edit `/etc/rancher/k3s/registries.yaml`:

```yaml
configs:
  old-registry.example.com:
    auth: {username: new-user, password: new-password}
    tls: {ca_file: /etc/rancher/k3s/registry-ca.crt} # the CA file you use today, or the new bundle
  new-registry.example.com:
    auth: {username: new-user, password: new-password}
    tls: {ca_file: /etc/rancher/k3s/registry-ca.crt}
```

Leave `tls` out if the certificate is signed by a public CA. If the certificate authority changes, first create the bundle described below and copy it to every node.

Keep any other settings you already have in the file, such as `mirrors`. Then restart one node at a time (`systemctl restart k3s`, or `k3s-agent` on agent nodes) and check a pull before you go to the next node:

```bash
crictl pull new-registry.example.com/some/image:tag
```

For other Kubernetes distributions, make the same change in their containerd registry settings.

### If the new certificate is signed by a new CA

Create both files before you edit the nodes. `old-ca.crt` is the CA the platform uses now, and `registry-ca.crt` holds the old and the new CA:

```bash
helm get values $INSTALLER -n kubeops -o json | jq -r '.registry.certs["ca.crt"] // empty' > old-ca.crt
cat old-ca.crt new-ca.crt > registry-ca.crt
grep -c 'BEGIN CERTIFICATE' old-ca.crt registry-ca.crt # both must be 1 or more
```

After the nodes, and **before** you change the address, give the platform the bundle too:

1. In `installer-values.yaml`, set `registry.certs."ca.crt"` to the bundle, and upgrade the installer (Step 3, item 2) with the old address.
2. Replace the CA in the releases and cluster profiles, on the hub and on every imported cluster. Imported clusters have no cluster profiles, so they report an unknown resource type for those two lines:

   ```bash
   source registry.sh
   for target in "helmreleases.helm.toolkit.fluxcd.io values" \
     "managedclustersetprofiles.profile.k8s.appscode.com features" \
     "managedclusterprofilebindings.profile.k8s.appscode.com features"; do
     registry_replace $target "$(cat old-ca.crt)" "$(cat registry-ca.crt)"
   done
   ```

3. On every imported cluster, also put the bundle in the secret named in `spec.certSecretRef` of the `bootstrap` repository.
4. Wait until everything is ready.

## Step 2: Update the pull secrets

Run this on every cluster. It covers both names, using the secret name set in `registry.imagePullSecrets` (`regcred` below).

```bash
source registry.sh
registry_pull_secret regcred "$NEW_USER" "$NEW_PASS" "$OLD" "$NEW"
```

Then check that KubeDB's operator uses this secret. It reads image manifests from the registry itself, so the node settings are not enough for it:

```bash
kubectl get statefulset -n kubedb kubedb-kubedb-provisioner -o yaml | grep image-pull-secrets
```

If nothing is listed, the operator gets `401 Unauthorized` and stops reconciling databases. Set the pull secret before you go on:

- On the hub and on imported clusters, in the `kubedb` release:

  ```bash
  kubectl patch helmrelease kubedb -n kubeops --type merge \
    -p '{"spec":{"values":{"global":{"imagePullSecrets":[{"name":"regcred"}]}}}}'
  ```

- For spoke clusters, in the cluster set profiles on the hub:

  ```bash
  sets=managedclustersetprofiles.profile.k8s.appscode.com
  for p in $(kubectl get $sets -o json | jq -r '.items[] | select(.spec.features.kubedb) | .metadata.name'); do
    kubectl patch $sets "$p" --type merge \
      -p '{"spec":{"features":{"kubedb":{"values":{"global":{"imagePullSecrets":[{"name":"regcred"}]}}}}}}'
  done
  ```

- Set `registry.imagePullSecrets` to `[regcred]` in `installer-values.yaml`, so that clusters you import later get the secret too.

## Step 3: Update the hub cluster

1. In `installer-values.yaml`, replace the old address with the new one and set the new login under `registry.credentials`:

   ```bash
   sed -i "s|$OLD|$NEW|g" installer-values.yaml
   ```

   `regcache` has its own `username` and `password`, and `options` can hold a copy of the settings. Update them too if they use the old login or address.

2. Upgrade the installer with the **same chart version**. Preview first by adding `--dry-run`:

   ```bash
   helm upgrade $INSTALLER $CHARTS/$INSTALLER --version $VERSION \
     -n kubeops -f installer-values.yaml \
     --username "$NEW_USER" --password "$NEW_PASS" --ca-file registry-ca.crt
   ```

   Leave out `--ca-file` if the certificate is signed by a public CA.

3. Some releases and all cluster profiles keep their own copy of the settings. Update them:

   ```bash
   source registry.sh
   hr=helmreleases.helm.toolkit.fluxcd.io
   sets=managedclustersetprofiles.profile.k8s.appscode.com
   bindings=managedclusterprofilebindings.profile.k8s.appscode.com

   for target in "$hr values" "$sets features" "$bindings features"; do
     registry_replace $target "$OLD" "$NEW"
     registry_login $target "$OLD_USER" "$OLD_PASS" "$NEW_USER" "$NEW_PASS"
   done
   ```

4. Wait until every release and repository is ready again. This can take 10 minutes or more:

   ```bash
   kubectl get helmreleases,helmrepositories -A
   kubectl get pods -A | grep -vE 'Running|Completed'
   ```

5. Offline installations also have the `acaas` release, which no other step updates. Change the address in `acaas-values.yaml` and upgrade `acaas` with the same chart version, as in the offline installation instructions.

Do not change the URL of a `HelmRepository` by hand on the hub. The platform updates it together with its login and CA.

## Step 4: Update the spoke clusters

The hub sends most spoke settings through Open Cluster Management, so Step 3 covers them. Wait for them to arrive on each spoke first. Then update what the hub does not deliver, such as the `cluster-manager-spoke` release. The commands leave releases that already have the new values alone. (A change made only on a spoke to a release that the hub delivers is undone.)

```bash
source registry.sh
hr=helmreleases.helm.toolkit.fluxcd.io
registry_replace $hr values "$OLD" "$NEW"
registry_login $hr values "$OLD_USER" "$OLD_PASS" "$NEW_USER" "$NEW_PASS"
```

## Step 5: Update imported clusters

A directly imported cluster keeps its own settings. Its `bootstrap` chart repository is created once, at import, and is never updated, so change it by hand: login secret first, then the URL.

```bash
source registry.sh
secret=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.secretRef.name}')
secret=${secret:-registry-login}
kubectl create secret generic "$secret" -n kubeops \
  --from-literal=username="$NEW_USER" --from-literal=password="$NEW_PASS" \
  --dry-run=client -o yaml | kubectl apply -f -
# A repository that cannot log in blocks the releases that would fix it, so link the secret before the URL changes.
kubectl patch helmrepository bootstrap -n kubeops --type merge -p "{\"spec\":{\"secretRef\":{\"name\":\"$secret\"}}}"
# If the CA changes, also put the CA bundle in the secret named in spec.certSecretRef.
registry_replace helmrepositories.source.toolkit.fluxcd.io url "$OLD" "$NEW"

hr=helmreleases.helm.toolkit.fluxcd.io
registry_replace $hr values "$OLD" "$NEW"
registry_login $hr values "$OLD_USER" "$OLD_PASS" "$NEW_USER" "$NEW_PASS"
```

## Step 6: Restart databases

KubeDB updates the database PetSets with the new image address, but running database pods keep the old one until they are restarted. First check that no PetSet still has the old address:

```bash
kubectl get petsets.apps.k8s.appscode.com -A -o json | jq -r --arg s "$OLD" '
  .items[] | select([.spec.template.spec | (.containers + (.initContainers // []))[].image | contains($s)] | any)
  | "\(.metadata.namespace)/\(.metadata.name)"'
```

It should print nothing. If it lists a PetSet, look for errors in the provisioner log (`kubectl logs -n kubedb kubedb-kubedb-provisioner-0`). Then restart each database with an ops request of its own kind, for example:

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

## Step 7: Check before you remove anything

On every cluster:

```bash
source registry.sh
registry_find "$OLD"
registry_find "$OLD_PASS"
kubectl get pods -A -o json | jq -r '.items[] | .spec | (.containers + (.initContainers // []))[].image' | grep -F "$OLD"
```

The first command should list only the pull secrets from Step 2, which still hold both names: one in `kubedb`, and one in `kubevault` if you have that namespace. The other two should print nothing (skip the second if the password did not change). Anything else is not updated yet.

- On the hub, `ManifestWork` objects are copies. They change when their profile changes.
- A running image with the old name is usually a database pod that is not restarted yet.
- Update anything you created yourself, for example a pull secret that a database refers to.

Then check the registry's access log. It should show no request for the old name or with the old login. A `401` without a user name is normal: it is the first request of a pull, before the login is sent.

## Step 8: Remove the old name and login

1. Remove the old login, then the old DNS name, from the registry.
2. Remove the old entry from `registries.yaml` on every node and restart one node at a time.
3. Remove the old name from the pull secrets on every cluster: `registry_pull_secret regcred "$NEW_USER" "$NEW_PASS" "$NEW"`.
4. On every cluster, make Flux download all charts again, to prove that nothing depends on the old name or login:

   ```bash
   since=$(date -u +%Y-%m-%dT%H:%M:%SZ)
   kubectl rollout restart deployment/source-controller -n flux-system
   kubectl rollout status deployment/source-controller -n flux-system
   kubectl get helmcharts.source.toolkit.fluxcd.io -A -o json | jq -r --arg t "$since" '
     .items[] | select((.status.artifact.lastUpdateTime // "") < $t) | "\(.metadata.namespace)/\(.metadata.name)"'
   ```

   Repeat the last command until it prints nothing. Every listed chart has not been downloaded again yet.
5. Keep the updated `installer-values.yaml` for the next platform upgrade. An old copy brings the old address back.

## Roll back

While the old name and login still work, run Steps 3 to 5 the other way round: swap the values of `OLD` and `NEW`, and of the old and new users and passwords. For the installer, upgrade with `installer-values.yaml.bak` instead of editing the file. Do not run "Before you begin" again, because it overwrites the backup.

## Not covered

- Images that the Kubernetes distribution pulls for itself (for example K3s system images).
- Images that a chart sets by default and that were never pointed at your registry. Check the running images for public addresses.
- Changing from a public CA to a private one. The releases and profiles have no CA setting to replace.
