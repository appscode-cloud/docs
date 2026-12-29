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

These steps were tested on K3s clusters: one hub, two spoke clusters and one imported cluster. The test changed the address, login and CA together. Changing only one of them, offline installations and the restart of the platform's own databases were not tested. Expect platform pods to restart several times while you work.

## Add first, remove last

Keep the old address and login working until the very end. Before you start, make sure that:

- the registry answers on both the old and the new DNS name, with the same images and charts;
- it accepts both the old and the new login on both names;
- its certificate is valid for the new name.

If the certificate authority (CA) changes too, the old name must keep serving the certificate from the old CA until Step 8. Only the new name serves the certificate from the new CA.

With this in place, a cluster that is only half updated can still pull, so you can change the address and the login in one pass. Without it, expect image and chart pulls to fail while you work.

Neither name may contain the other. For example, you cannot change `registry.example.com` to `new.registry.example.com` with these commands. A name is a host with an optional port.

To change only a password, create a second user with the new password, because one user cannot have two passwords at once. Keep the address, so `OLD` and `NEW` are the same, and then:

- write one entry per name in the node settings (Step 1);
- skip Step 6 and the two checks in Step 7 that search for `$OLD`;
- in Step 8, remove **only** the old login. Keep the DNS name, the node settings and the pull secrets.

If you change only the address and keep the login, do not remove the login in Step 8.

## Before you begin

You need `bash`, `kubectl`, `helm` 3.13 or newer, `jq` 1.6 or newer, an admin kubeconfig for every cluster, and root access to every node.

Work in a new, empty directory for each change. If you have to open a new shell later, go back to that directory and run these commands again: they keep the files already saved.

Set the names used in the commands below, with `KUBECONFIG` pointing to the hub:

```bash
export OLD=old-registry.example.com NEW=new-registry.example.com
export OLD_USER='old-user' OLD_PASS='old-password'
export NEW_USER='new-user' NEW_PASS='new-password'

export INSTALLER=$(helm list -n kubeops -q | grep -E '^(ace|akp)-installer$')
export VERSION=$(helm list -n kubeops -f "^$INSTALLER\$" -o json | jq -r '.[0].chart' | sed "s/^$INSTALLER-//")
export CHARTS=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.url}' | sed "s|$OLD|$NEW|")
echo "$INSTALLER $VERSION $CHARTS"
[[ $CHARTS == *"$NEW"* ]] || echo "STOP: the chart URL does not contain NEW. Check OLD and NEW."
```

Save the values the platform was installed with, and keep a backup. Both files contain the registry password, so store them safely.

```bash
[ -e installer-values.yaml ] || helm get values $INSTALLER -n kubeops -o yaml > installer-values.yaml
[ -e installer-values.yaml.bak ] || cp installer-values.yaml installer-values.yaml.bak
```

Save the CA that the platform trusts today. The file stays empty, and `CA` stays unset, if the registry certificate is signed by a public CA:

```bash
[ -e old-ca.crt ] || helm get values $INSTALLER -n kubeops -o json | jq -r '.registry.certs["ca.crt"] // empty' > old-ca.crt
[ -e registry-ca.crt ] || cp old-ca.crt registry-ca.crt
export CA=$([ -s registry-ca.crt ] && echo registry-ca.crt)
```

If the new certificate is signed by a **new** CA, put that CA certificate in `new-ca.crt` and build a file with both:

```bash
[ -s new-ca.crt ] && cat old-ca.crt new-ca.crt > registry-ca.crt
export CA=registry-ca.crt
grep -c 'BEGIN CERTIFICATE' old-ca.crt registry-ca.crt
```

The second number must be larger than the first. If it is not, `new-ca.crt` is missing or empty. If the first number is 0, you are changing from a public CA, which this guide does not cover.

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

# registry_pull_secret NAME USER PASSWORD SERVER...: add a login for every SERVER to an image pull secret.
# Logins that the secret already has for other servers are kept.
registry_pull_secret() {
  local name=$1 user=$2 pass=$3 ns cfg old found
  [ -n "$name" ] && [ -n "$user" ] && [ -n "$pass" ] && [ -n "$4" ] ||
    { echo "registry_pull_secret: NAME USER PASSWORD SERVER... are required" >&2; return 1; }
  shift 3
  cfg=$(jq -nc --arg u "$user" --arg p "$pass" \
    '{auths: ([$ARGS.positional[] | {(.): {username: $u, password: $p, auth: ("\($u):\($p)" | @base64)}}] | add)}' \
    --args "$@")
  for ns in kubedb kubevault; do
    found=$(kubectl get namespace "$ns" --ignore-not-found -o name) || return 1
    [ -n "$found" ] || continue
    # Stop if the secret cannot be read: replacing it blindly would drop its other logins.
    old=$(kubectl get secret "$name" -n "$ns" --ignore-not-found -o json) || return 1
    old=$(jq -c '.data[".dockerconfigjson"] // empty | @base64d | fromjson' <<<"$old") || return 1
    [ -n "$old" ] || old='{}'
    jq -nc --argjson a "$old" --argjson b "$cfg" '{auths: (($a.auths // {}) + $b.auths)}' |
      kubectl create secret generic "$name" -n "$ns" --type=kubernetes.io/dockerconfigjson \
        --from-file=.dockerconfigjson=/dev/stdin --dry-run=client -o yaml | kubectl apply -f -
  done
}

# registry_forget_server NAME SERVER: remove the login for SERVER from an image pull secret.
registry_forget_server() {
  local ns cfg
  [ -n "$1" ] && [ -n "$2" ] || { echo "registry_forget_server: NAME SERVER are required" >&2; return 1; }
  [ "$2" != "${NEW:-}" ] || { echo "registry_forget_server: $2 is the address in use" >&2; return 1; }
  for ns in kubedb kubevault; do
    cfg=$(kubectl get secret "$1" -n "$ns" --ignore-not-found -o json) || return 1
    cfg=$(jq -c --arg s "$2" '.data[".dockerconfigjson"] // empty | @base64d | fromjson | del(.auths[$s])' <<<"$cfg") || return 1
    [ -n "$cfg" ] || continue
    printf '%s' "$cfg" | kubectl create secret generic "$1" -n "$ns" --type=kubernetes.io/dockerconfigjson \
      --from-file=.dockerconfigjson=/dev/stdin --dry-run=client -o yaml | kubectl apply -f -
  done
}

# registry_charts URL USER PASSWORD [CA_FILE]: compare the charts that Flux holds on this cluster with what URL serves.
registry_charts() {
  local chart version digest dir got err n=0
  [ -n "$1" ] || { echo "registry_charts: no chart URL" >&2; return 1; }
  [ -z "${4:-}" ] || [ -s "$4" ] || { echo "registry_charts: CA file $4 is missing or empty" >&2; return 1; }
  while read -r chart version digest; do
    n=$((n + 1))
    dir=$(mktemp -d)
    if err=$(helm pull "$1/$chart" --version "${version%%+*}" ${2:+--username "$2" --password "$3"} ${4:+--ca-file "$4"} -d "$dir" 2>&1 >/dev/null </dev/null); then
      got=sha256:$(sha256sum "$dir"/*.tgz | cut -d' ' -f1)
      [ "$got" = "$digest" ] || echo "DIFFERENT $chart $version"
    else
      echo "MISSING $chart $version: $(tail -n 1 <<<"$err")"
    fi
    rm -rf "$dir"
  done < <(kubectl get helmcharts.source.toolkit.fluxcd.io -A -o json |
    jq -r '.items[] | select(.status.artifact) | "\(.spec.chart) \(.status.artifact.revision) \(.status.artifact.digest)"' | sort -u)
  echo "compared $n charts"
  [ "$n" -gt 0 ]
}
```

## Check that the new address serves the same charts

Flux downloads charts again during this change, because it restarts with its new image address. If the new address serves different content under a version number that you run now, for example because the version was published again, the platform is upgraded while you only meant to move it. Run this on every cluster before you change anything:

```bash
source registry.sh
registry_charts "$CHARTS" "$NEW_USER" "$NEW_PASS" "$CA"
```

The command should print only `compared N charts`. Fix every `MISSING` or `DIFFERENT` chart in the new registry, for example by copying it from the old one, before you continue. A chart from a repository that is not the platform's shows as `MISSING`; check it against its own repository. The installer chart is checked in Step 3.

## Step 1: Prepare every node

On every node of every cluster, add the new name and use the new login for both names. For K3s, edit `/etc/rancher/k3s/registries.yaml`:

```yaml
configs:
  old-registry.example.com:
    auth: {username: new-user, password: new-password}
    tls: {ca_file: /etc/rancher/k3s/reg-ca.crt} # keep the path you use today
  new-registry.example.com:
    auth: {username: new-user, password: new-password}
    tls: {ca_file: /etc/rancher/k3s/reg-ca.crt}
```

Leave `tls` out if the certificate is signed by a public CA. If the certificate authority changes, copy `registry-ca.crt` to the `ca_file` path on every node.

Also change whatever sets up **new** nodes, such as node group templates, Cluster API objects, cloud-init or provisioning scripts. Otherwise nodes added later cannot pull.

Keep any other settings you already have in the file. If `mirrors` entries point to the old name, point them to the new one. Then restart one node at a time (`systemctl restart k3s`, or `k3s-agent` on agent nodes) and check a pull before you go to the next node:

```bash
crictl pull new-registry.example.com/some/image:tag
```

For other Kubernetes distributions, make the same change in their containerd registry settings.

### If the new certificate is signed by a new CA

After the nodes, and **before** you change the address, give the platform the bundle too:

1. In `installer-values.yaml`, set `registry.certs."ca.crt"` to the bundle, and upgrade the installer (Step 3, item 2) while `installer-values.yaml` still has the old address.
2. Replace the CA in the releases and cluster profiles, on the hub, every spoke cluster and every imported cluster. Only the hub has cluster profiles, so the other clusters report an unknown resource type for those two lines:

   ```bash
   source registry.sh
   for target in "helmreleases.helm.toolkit.fluxcd.io values" \
     "managedclustersetprofiles.profile.k8s.appscode.com features" \
     "managedclusterprofilebindings.profile.k8s.appscode.com features"; do
     registry_replace $target "$(cat old-ca.crt)" "$(cat registry-ca.crt)"
   done
   ```

3. On every imported cluster, also put the bundle in the secret of the `bootstrap` repository:

   ```bash
   cs=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.certSecretRef.name}')
   kubectl create secret generic "$cs" -n kubeops --from-file=ca.crt=registry-ca.crt \
     --dry-run=client -o yaml | kubectl apply -f -
   ```

4. Wait until everything is ready.

## Step 2: Update the pull secrets

Run this on every cluster. It adds the new login for both names to the secret named in `registry.imagePullSecrets` (`regcred` below), and keeps its logins for other registries.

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

- For spoke clusters, in the cluster set profiles on the hub. Profiles that already list a pull secret are left alone, so check that they list the one you updated:

  ```bash
  sets=managedclustersetprofiles.profile.k8s.appscode.com
  for p in $(kubectl get $sets -o json | jq -r '.items[] | select(.spec.features.kubedb)
      | select((.spec.features.kubedb.values.global.imagePullSecrets // []) | length == 0) | .metadata.name'); do
    kubectl patch $sets "$p" --type merge \
      -p '{"spec":{"features":{"kubedb":{"values":{"global":{"imagePullSecrets":[{"name":"regcred"}]}}}}}}'
  done
  ```

- Add `regcred` to `registry.imagePullSecrets` in `installer-values.yaml`, so that clusters you import later get the secret too.

## Step 3: Update the hub cluster

1. In `installer-values.yaml`, replace the old address with the new one and set the new login under `registry.credentials`:

   ```bash
   sed -i "s|$OLD|$NEW|g" installer-values.yaml
   ```

   `regcache` has its own `username` and `password`, and `options` can hold a copy of the settings. Update them too if they use the old login or address.

2. Upgrade the installer with the **same chart version**. First compare what the upgrade would apply with what is installed:

   ```bash
   upgrade() {
     helm upgrade $INSTALLER $CHARTS/$INSTALLER --version $VERSION -n kubeops -f installer-values.yaml \
       --username "$NEW_USER" --password "$NEW_PASS" ${CA:+--ca-file $CA} "$@"
   }
   diff <(helm get manifest $INSTALLER -n kubeops) \
        <(upgrade --dry-run=server | awk '/^NOTES:/{m=0} m; /^MANIFEST:/{m=1}')
   ```

   Only registry settings may differ: addresses, logins, CA and pull secrets. Anything else, such as a chart version, means that the chart published under this version has changed. Stop there. If the differences are as expected, apply them:

   ```bash
   upgrade
   ```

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

5. Offline installations also have the `acaas` release, which no other step updates. Save its current values:

   ```bash
   [ -e acaas-values.yaml ] || helm get values acaas -n ace -o yaml > acaas-values.yaml
   ```

   Change the address and login in `acaas-values.yaml`, then upgrade with the same chart version:

   ```bash
   acaas=$(helm list -n ace -f '^acaas$' -o json | jq -r '.[0].chart' | sed 's/^acaas-//')
   helm upgrade acaas $CHARTS/acaas --version "$acaas" -n ace -f acaas-values.yaml \
     --username "$NEW_USER" --password "$NEW_PASS" ${CA:+--ca-file $CA}
   ```

Do not change the URL of a `HelmRepository` by hand on the hub. The platform updates it together with its login and CA.

## Step 4: Update the spoke clusters

The hub sends most spoke settings through Open Cluster Management, so Step 3 covers them. Wait for them to arrive on each spoke first: `kubectl get helmrelease kubedb -n kubeops -o yaml` on the spoke then shows the new address or login, and so does `kubectl get helmrepository bootstrap -n kubeops -o yaml` for the address. Then update what the hub does not deliver, such as the `cluster-manager-spoke` release. The commands leave releases that already have the new values alone. (A change made only on a spoke to a release that the hub delivers is undone.)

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

KubeDB updates the database PetSets with the new image address, but running database pods keep the old one until they are restarted. On the hub this includes the platform's own databases in the `ace` namespace; restarting them interrupts the platform for a short time. First check that no PetSet still has the old address:

```bash
kubectl get petsets.apps.k8s.appscode.com -A -o json | jq -r --arg s "$OLD" '
  .items[] | select([.spec.template.spec | (.containers + (.initContainers // []))[] | (.image // "") | contains($s)] | any)
  | "\(.metadata.namespace)/\(.metadata.name)"'
```

It should print nothing. If it lists a PetSet, look for errors in the provisioner log (`kubectl logs -n kubedb kubedb-kubedb-provisioner-0`). A database with one replica is down while it restarts, so restart one at a time and wait until the request succeeds. Restart each database with an ops request of its own kind, for example:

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
kubectl get pods -A --field-selector=status.phase!=Succeeded -o json | jq -r '.items[] | "\(.metadata.namespace)/\(.metadata.name)" as $pod
  | .spec | (.containers + (.initContainers // []))[] | "\($pod) \(.image // "")"' | grep -F "$OLD"
```

The first command should list only the pull secrets from Step 2, which still hold both names: one in `kubedb`, and one in `kubevault` if you have that namespace. The other two should print nothing (skip the second if the password did not change). Anything else is not updated yet.

- On the hub, `ManifestWork` objects are copies. They change when their profile changes.
- A running image with the old name is usually a database pod that is not restarted yet.
- Update anything you created yourself, for example a pull secret that a database refers to.

Then make Flux download every chart again, on every cluster. This proves, while you can still go back, that the new name, login and CA work:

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

Repeat the last `downloads | jq` command until it prints nothing: each listed chart has not been downloaded again yet. If one stays, `kubectl describe` it to see why.

Then check the registry's access log. It should show no request for the old name or with the old login. A `401` without a user name is normal: it is the first request of a pull, before the login is sent.

## Step 8: Remove the old name and login

1. Remove the old login, then the old DNS name, from the registry.
2. Remove the old entry from `registries.yaml` on every node and restart one node at a time.
3. Remove the old name from the pull secrets on every cluster: `registry_forget_server regcred "$OLD"`.
4. Keep the updated `installer-values.yaml` for the next platform upgrade. An old copy brings the old address back.
5. Check once more: repeat the chart download from Step 7 on every cluster, and pull one image on every node with `crictl pull`.

## Roll back

You can go back while the old name and login still work, that is, before Step 8.

1. Swap the values of `OLD` and `NEW`, and of the old and new users and passwords. Run the `export INSTALLER`, `VERSION` and `CHARTS` commands again.
2. If you go back because the new login does not work, put the old login back in the node settings and pull secrets (Steps 1 and 2).
3. Run Steps 3 to 6 again. Edit your current `installer-values.yaml`; do not use the `.bak` file, which holds neither the new CA nor the pull secret setting.
4. Run the checks in Step 7.

## Not covered

- Images that the Kubernetes distribution pulls for itself (for example K3s system images).
- Images that a chart sets by default and that were never pointed at your registry. Check the running images for public addresses.
- Changing between a public CA and a private one, in either direction.
- A new CA without a new address.
- Removing the old CA from the bundle afterwards. It stays trusted until you do.
- Images published again under the same tag. The chart check does not compare images.
- Registries that need client certificates, or that are used without TLS verification.
- Installations that deploy with Argo CD instead of Flux.
