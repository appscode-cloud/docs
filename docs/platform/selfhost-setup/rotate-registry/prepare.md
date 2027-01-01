---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-prepare
    name: Prepare
    parent: selfhost-setup-rotate-registry
    weight: 10
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Prepare

You need `bash`, `kubectl`, `helm` 3.13 or newer, `jq` 1.6 or newer, an admin kubeconfig for every cluster, and root access to every node.

Work in a new directory. The files you save there contain passwords.

## Variables

Save as `vars.sh`, and load it in every new shell:

```bash
export OLD=old-registry.example.com NEW=new-registry.example.com   # host or host:port
export OLD_USER='old-user' OLD_PASS='old-password'
export NEW_USER='new-user' NEW_PASS='new-password'
export REG_FLAGS=''   # changed only for your own CA
```

## Installer values

With `KUBECONFIG` pointing to the hub, run this **once**. It adds the installer, its version and the new chart address to `vars.sh`:

```bash
source vars.sh
INSTALLER=$(helm list -n kubeops -q | grep -E '^(ace|akp)-installer$')
VERSION=$(helm list -n kubeops -f "^$INSTALLER\$" -o json | jq -r '.[0].chart' | sed "s/^$INSTALLER-//")
CHARTS=$(kubectl get helmrepository bootstrap -n kubeops -o jsonpath='{.spec.url}' | sed "s|$OLD|$NEW|")
echo "export INSTALLER=$INSTALLER VERSION=$VERSION CHARTS=$CHARTS" | tee -a vars.sh
[[ $CHARTS == *"$NEW"* ]] || echo "STOP: CHARTS does not contain NEW. Check OLD and NEW, and remove the line from vars.sh."
```

Then save the values and a backup:

```bash
[ -e installer-values.yaml ] || helm get values $INSTALLER -n kubeops -o yaml > installer-values.yaml
[ -e installer-values.yaml.bak ] || cp installer-values.yaml installer-values.yaml.bak
```

## Helper commands

Save as `registry.sh`, and load it with `source registry.sh`. The commands work on the cluster that `KUBECONFIG` points to.

```bash
# registry_find STRING: list objects that contain STRING (Secrets are decoded).
registry_find() {
  local r known rc=0
  [ -n "$1" ] || { echo "registry_find: nothing to search for" >&2; return 1; }
  known=$(kubectl api-resources -o name) || return 1
  for r in helmreleases.helm.toolkit.fluxcd.io helmrepositories.source.toolkit.fluxcd.io \
    secrets configmaps deployments.apps statefulsets.apps daemonsets.apps cronjobs.batch \
    petsets.apps.k8s.appscode.com features.ui.k8s.appscode.com clusterchartpresets.charts.x-helm.dev \
    functions.addons.kubestash.com \
    manifestworkreplicasets.work.open-cluster-management.io manifestworks.work.open-cluster-management.io \
    managedclusterprofilebindings.profile.k8s.appscode.com managedclustersetprofiles.profile.k8s.appscode.com \
    addontemplates.addon.open-cluster-management.io addondeploymentconfigs.addon.open-cluster-management.io \
    klusterlets.operator.open-cluster-management.io clustermanagers.operator.open-cluster-management.io \
    $(kubectl api-resources --api-group=catalog.kubedb.com -o name) \
    $(kubectl api-resources --api-group=catalog.kubevault.com -o name); do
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

# registry_patch RESOURCE: apply the JSON patches produced below.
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

# registry_replace RESOURCE FIELD FROM TO: replace text inside .spec.FIELD of every object.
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

# registry_login RESOURCE FIELD: replace the old username and password pair inside .spec.FIELD.
registry_login() {
  [ -n "$OLD_USER" ] && [ -n "$OLD_PASS" ] && [ -n "$NEW_USER" ] && [ -n "$NEW_PASS" ] ||
    { echo "registry_login: load vars.sh first" >&2; return 1; }
  kubectl get "$1" -A -o json | jq -c --arg k "$2" --arg ou "$OLD_USER" --arg op "$OLD_PASS" --arg nu "$NEW_USER" --arg np "$NEW_PASS" '
    .items[]
    | .spec[$k] as $old | select($old != null)
    | ($old | walk(if type == "object" and .username == $ou and .password == $op
                   then .username = $nu | .password = $np else . end)) as $new
    | select($new != $old)
    | {ns: (.metadata.namespace // ""), name: .metadata.name, patch: [{op: "replace", path: "/spec/\($k)", value: $new}]}' |
    registry_patch "$1"
}

# registry_pull_secret NAME: add the new login for both names, and keep all other logins.
registry_pull_secret() {
  local ns cfg old found
  [ -n "$1" ] && [ -n "$OLD" ] && [ -n "$NEW" ] && [ -n "$NEW_USER" ] && [ -n "$NEW_PASS" ] ||
    { echo "registry_pull_secret: give a NAME and load vars.sh" >&2; return 1; }
  cfg=$(jq -nc --arg u "$NEW_USER" --arg p "$NEW_PASS" --arg a "$OLD" --arg b "$NEW" \
    '{username: $u, password: $p, auth: ("\($u):\($p)" | @base64)} as $l | {auths: {($a): $l, ($b): $l}}')
  for ns in kubedb kubevault; do
    found=$(kubectl get namespace "$ns" --ignore-not-found -o name) || return 1
    [ -n "$found" ] || continue
    old=$(kubectl get secret "$1" -n "$ns" --ignore-not-found -o json) || return 1
    old=$(jq -c '.data[".dockerconfigjson"] // empty | @base64d | fromjson' <<<"$old") || return 1
    [ -n "$old" ] || old='{}'
    jq -nc --argjson a "$old" --argjson b "$cfg" '{auths: (($a.auths // {}) + $b.auths)}' |
      kubectl create secret generic "$1" -n "$ns" --type=kubernetes.io/dockerconfigjson \
        --from-file=.dockerconfigjson=/dev/stdin --dry-run=client -o yaml | kubectl apply -f -
  done
}

# registry_forget_server NAME: remove the old name from a pull secret.
registry_forget_server() {
  local ns cfg
  [ -n "$1" ] && [ -n "$OLD" ] && [ "$OLD" != "$NEW" ] ||
    { echo "registry_forget_server: give a NAME; OLD and NEW must differ" >&2; return 1; }
  for ns in kubedb kubevault; do
    cfg=$(kubectl get secret "$1" -n "$ns" --ignore-not-found -o json) || return 1
    cfg=$(jq -c --arg s "$OLD" '.data[".dockerconfigjson"] // empty | @base64d | fromjson | del(.auths[$s])' <<<"$cfg") || return 1
    [ -n "$cfg" ] || continue
    printf '%s' "$cfg" | kubectl create secret generic "$1" -n "$ns" --type=kubernetes.io/dockerconfigjson \
      --from-file=.dockerconfigjson=/dev/stdin --dry-run=client -o yaml | kubectl apply -f -
  done
}

# registry_charts: compare the charts Flux holds on this cluster with what the new name serves.
registry_charts() {
  local chart version digest dir got err n=0
  [ -n "$CHARTS" ] && [ -n "$NEW_USER" ] || { echo "registry_charts: load vars.sh first" >&2; return 1; }
  while read -r chart version digest; do
    n=$((n + 1))
    dir=$(mktemp -d)
    if err=$(helm pull "$CHARTS/$chart" --version "${version%%+*}" --username "$NEW_USER" --password "$NEW_PASS" \
      $REG_FLAGS -d "$dir" 2>&1 >/dev/null </dev/null); then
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

# registry_upgrade [HELM_FLAGS]: upgrade the installer on the hub with installer-values.yaml.
registry_upgrade() {
  helm upgrade "$INSTALLER" "$CHARTS/$INSTALLER" --version "$VERSION" -n kubeops -f installer-values.yaml \
    --username "$NEW_USER" --password "$NEW_PASS" $REG_FLAGS "$@"
}

# registry_diff: show what registry_upgrade would change.
registry_diff() {
  diff <(helm get manifest "$INSTALLER" -n kubeops) \
    <(registry_upgrade --dry-run=server | awk '/^NOTES:/{m=0} m; /^MANIFEST:/{m=1}')
}
```
