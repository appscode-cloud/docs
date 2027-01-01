---
title: Changelog | ACE
description: Changelog
menu:
  docs_{{.version}}:
    identifier: changelog-ace-v2026.10.30
    name: Changelog-v2026.10.30
    parent: welcome
    weight: 20261030
product_name: ace
menu_name: docs_{{.version}}
section_menu_id: welcome
url: /docs/{{.version}}/welcome/changelog-v2026.10.30/
aliases:
  - /docs/{{.version}}/CHANGELOG-v2026.10.30/
---

# ACE v2026.10.30 (2026-12-17)


## [appscode-cloud/b3](https://github.com/appscode-cloud/b3)

### [v2026.10.30](https://github.com/appscode-cloud/b3/releases/tag/v2026.10.30)

- [cd4225c4](https://github.com/appscode-cloud/b3/commit/cd4225c43a) Create image pull secrets on OCM-imported and add-as-spoke clusters (#1802)
- [5fb3f325](https://github.com/appscode-cloud/b3/commit/5fb3f32578) Stop perses sync from duplicating teams and members (#1746)
- [6ce0bbe7](https://github.com/appscode-cloud/b3/commit/6ce0bbe7a6) Add selfhost server and render older installer versions via Job (#1687)
- [7a335f02](https://github.com/appscode-cloud/b3/commit/7a335f02d7) Set flux helm-controller concurrency to 10 (#1745)
- [72956c0a](https://github.com/appscode-cloud/b3/commit/72956c0ad2) Name the parent of nested progress steps (#1740)
- [0c2803e7](https://github.com/appscode-cloud/b3/commit/0c2803e7ed) Orphan featureset ManifestWorks safely and clear stale kube-ui-server finalizers (#1739)
- [b2d2f936](https://github.com/appscode-cloud/b3/commit/b2d2f9365c) Fix spoke cluster removal (#1738)
- [898f3c39](https://github.com/appscode-cloud/b3/commit/898f3c39f1) Update lib-selfhost
- [12c6cb3d](https://github.com/appscode-cloud/b3/commit/12c6cb3de5) Update sign-in, sign-up and account recovery page design
- [4ec5ba6a](https://github.com/appscode-cloud/b3/commit/4ec5ba6a71) Update sign-in/up, activation etc ui
- [c55a50ca](https://github.com/appscode-cloud/b3/commit/c55a50ca78) Fix dummy billing data generation and make setup failures (#1736)
- [d41bd36a](https://github.com/appscode-cloud/b3/commit/d41bd36a8d) Silence errcheck on intentional poller result drains (#1734)
- [b0074ac7](https://github.com/appscode-cloud/b3/commit/b0074ac7a6) Use cert-manager for kubestash webhook certs on OCM spokes (#1733)
- [eaf21983](https://github.com/appscode-cloud/b3/commit/eaf21983ff) Skip fluxcd/fargocd wait when b3 installs fargocd itself (#1732)
- [c1fea9ce](https://github.com/appscode-cloud/b3/commit/c1fea9cef5) Update lib-selfhost
- [e8f04ff5](https://github.com/appscode-cloud/b3/commit/e8f04ff5eb) Use cert-manager for kubestash webhook serving certs (#1731)
- [18ed78c4](https://github.com/appscode-cloud/b3/commit/18ed78c4e4) Skip HelmChart reconcile when source-controller is absent (#1728)
- [9c216694](https://github.com/appscode-cloud/b3/commit/9c2166945b) Skip flux2 readiness wait on fargocd-managed clusters (#1727)
- [603c4a48](https://github.com/appscode-cloud/b3/commit/603c4a4830) Skip Flux reconcile-handled check for fargocd-managed kube-ui-server HelmRelease (#1726)
- [3562cf73](https://github.com/appscode-cloud/b3/commit/3562cf7373) Update lib-selfhost
- [cdb09a1a](https://github.com/appscode-cloud/b3/commit/cdb09a1a55) Reuse existing Argo CD cluster Secret instead of creating a duplicate (#1724)
- [a9780a41](https://github.com/appscode-cloud/b3/commit/a9780a41b3) Run Cadence in `make setup` cmd (#1723)
- [e08a34e5](https://github.com/appscode-cloud/b3/commit/e08a34e570) Update dependencies
- [fc009f40](https://github.com/appscode-cloud/b3/commit/fc009f4000) Use AKP installer chart (#1720)
- [fa9a436f](https://github.com/appscode-cloud/b3/commit/fa9a436f1a) Recover task panics and wait on import operation in setup job (#1717)
- [ce00013b](https://github.com/appscode-cloud/b3/commit/ce00013b9e) Wait for the synced opscenter-features cred Secret before upgrading a spoke (#1719)
- [4968307d](https://github.com/appscode-cloud/b3/commit/4968307deb) Show cluster name in the licensed cluster page (#1700)
- [da0639fb](https://github.com/appscode-cloud/b3/commit/da0639fb47) Ship opscenter-features creds to spokes via the config-syncer addon (#1705)
- [78e4971b](https://github.com/appscode-cloud/b3/commit/78e4971bbd) Use restructured ArgoCD options; honor managedArgo cluster name and namespace (#1718)
- [15a705f6](https://github.com/appscode-cloud/b3/commit/15a705f620) Let client orgs pick a Thanos retention from the TelemetryStack (#1712)
- [17ffdc5f](https://github.com/appscode-cloud/b3/commit/17ffdc5f9e) Fix cluster operation poller on Postgres (#1716)
- [26c3d612](https://github.com/appscode-cloud/b3/commit/26c3d612ac) Use ecdsa.PublicKey.Bytes for JWK coordinates
- [03d10129](https://github.com/appscode-cloud/b3/commit/03d101295a) Migrate nats jobs to cadence (#1487)
- [cee51c6c](https://github.com/appscode-cloud/b3/commit/cee51c6c27) Treat config-syncer as an OCM addon when the hub runs config-syncer-manager (#1715)
- [37028046](https://github.com/appscode-cloud/b3/commit/370280462d) Fix paging in proxy list: keep continue with filter, skip sort when limited (#1693)
- [17c143ac](https://github.com/appscode-cloud/b3/commit/17c143ac8a) Refresh HelmRelease resourceVersion before each feature apply attempt (#1714)
- [3ec3740b](https://github.com/appscode-cloud/b3/commit/3ec3740bc5) fix(tests): use plural resource names for billing test events (#1713)
- [5b527be1](https://github.com/appscode-cloud/b3/commit/5b527be103) Use namespace UID for argocd-agent securityContext on OpenShift (#1711)
- [1cb9bc1d](https://github.com/appscode-cloud/b3/commit/1cb9bc1d99) Wait for sweep to be done in test fixtures for every integration test run (#1710)
- [8ab0dd1e](https://github.com/appscode-cloud/b3/commit/8ab0dd1efc) Set Argo CD / argocd-agent chart values for OpenShift; pin fargocd version (#1709)
- [7bccdbc9](https://github.com/appscode-cloud/b3/commit/7bccdbc90d) Generate siteInfo events in local dummy data generation (#1708)
- [742beab2](https://github.com/appscode-cloud/b3/commit/742beab24d) Fill opscenter-features preset creds from the ace-installer-cred Secret (#1704)
- [0b135860](https://github.com/appscode-cloud/b3/commit/0b13586065) Move opscenter-features and service-backend creds to valuesFrom Secrets (#1703)
- [7266c4a1](https://github.com/appscode-cloud/b3/commit/7266c4a185) Add default opscenter-core features on cluster set auto-update (#1702)
- [f0dc5ff9](https://github.com/appscode-cloud/b3/commit/f0dc5ff9d5) Verify issued licenses against the issuing CA (#1701)
- [d0630d42](https://github.com/appscode-cloud/b3/commit/d0630d4204) Prepare for release v2026.11.30 (#1699)



## [appscode-cloud/installer](https://github.com/appscode-cloud/installer)

### [v2026.10.30](https://github.com/appscode-cloud/installer/releases/tag/v2026.10.30)

- [a349c3f1](https://github.com/appscode-cloud/installer/commit/a349c3f1) Pull billing and ace gateway images from the private registry
- [40a4d2a3](https://github.com/appscode-cloud/installer/commit/40a4d2a3) Support OpenShift 4.18 to 5.0 in the bundle (#1426)
- [576e21bc](https://github.com/appscode-cloud/installer/commit/576e21bc) Fix kubedb leftovers in olm.mk (bundle-replace-image-digest etc.) (#1428)
- [108500e2](https://github.com/appscode-cloud/installer/commit/108500e2) Bump github.com/klauspost/compress to v1.20.5 (#1427)
- [c5d72313](https://github.com/appscode-cloud/installer/commit/c5d72313) Enable Rotate Auth action in kubedb-ui-presets outline filters (#1423)
- [fbc1a9e6](https://github.com/appscode-cloud/installer/commit/fbc1a9e6) Stop deleting ace-gw-cert in ace cleaner hook (#1422)
- [e1f6ad61](https://github.com/appscode-cloud/installer/commit/e1f6ad61) Add selfhost-api chart for b3 selfhost server (#1399)
- [f8333075](https://github.com/appscode-cloud/installer/commit/f8333075) Add backupStorage toggle to kubedb-ui-presets (#1421)
- [5f6d8b43](https://github.com/appscode-cloud/installer/commit/5f6d8b43) Omit gateway certificate commonName when domain exceeds 64 bytes (#1420)
- [d3e813c1](https://github.com/appscode-cloud/installer/commit/d3e813c1) Redirect ACaaS docs to KubeDB platform (#1419)
- [db61196f](https://github.com/appscode-cloud/installer/commit/db61196f) Update kubedb,kubestash,kubevault,hub-cluster-robot
- [7487ae21](https://github.com/appscode-cloud/installer/commit/7487ae21) Use scanner v2026.11.11 version (#1414)
- [9e68dfea](https://github.com/appscode-cloud/installer/commit/9e68dfea) Use ghcr.io/appscode-images/cadence-server as default Cadence server image (#1418)
- [268d0d74](https://github.com/appscode-cloud/installer/commit/268d0d74) Add serverJob.enabled to Cadence schema values (#1417)
- [148b8b82](https://github.com/appscode-cloud/installer/commit/148b8b82) Fix Cadence schema version reset to 0.0 on ace chart upgrades
- [0c2dbbc1](https://github.com/appscode-cloud/installer/commit/0c2dbbc1) Always use cert-manager for kubestash webhook certs (#1415)
- [dc87083a](https://github.com/appscode-cloud/installer/commit/dc87083a) Unblock Argo-managed HelmRelease deletion faster in delete-helmrelease.sh
- [4ff9b4a7](https://github.com/appscode-cloud/installer/commit/4ff9b4a7) Mount schema-state emptyDir in cadence schema hook Job (#1413)
- [c1e013c7](https://github.com/appscode-cloud/installer/commit/c1e013c7) Use FeatureSet-specific icons in opscenter-features (#1412)
- [0c25b59c](https://github.com/appscode-cloud/installer/commit/0c25b59c) Render cadence schema Job as an Argo CD Sync hook (#1411)
- [44243661](https://github.com/appscode-cloud/installer/commit/44243661) Use cert-manager for kubestash webhook certs ; Use cluster-proxy v2026.11.11 (#1410)
- [c56dca48](https://github.com/appscode-cloud/installer/commit/c56dca48) Use aceshifter v0.0.4 and openfga-alerts v2026.7.14 (#1407)
- [b0872c7a](https://github.com/appscode-cloud/installer/commit/b0872c7a) Use ace postgres image for cadence schema init container (#1406)
- [75b43a6a](https://github.com/appscode-cloud/installer/commit/75b43a6a) Fix ace sync under Argo CD (#1405)
- [25a9aeb2](https://github.com/appscode-cloud/installer/commit/25a9aeb2) Disable ace-user-roles in kubestash feature (#1404)
- [f1417f3a](https://github.com/appscode-cloud/installer/commit/f1417f3a) Omit empty hosts in IngressTLS (#1403)
- [292f9e80](https://github.com/appscode-cloud/installer/commit/292f9e80) Pick Gateway API versions from what the cluster serves (#1401)
- [0fb8491c](https://github.com/appscode-cloud/installer/commit/0fb8491c) Speed up ACE removal and fix Argo CD mode cleanup (#1402)
- [c5630677](https://github.com/appscode-cloud/installer/commit/c5630677) Fix AKP release image publishing (#1398)
- [bb119a67](https://github.com/appscode-cloud/installer/commit/bb119a67) Publish AKP installer release artifacts (#1397)
- [f9d2e87a](https://github.com/appscode-cloud/installer/commit/f9d2e87a) Refresh legacy installer chart dependencies (#1396)
- [49844ada](https://github.com/appscode-cloud/installer/commit/49844ada) Add AKP installer chart and OLM bundle (#1395)
- [f303e916](https://github.com/appscode-cloud/installer/commit/f303e916) Update chartRef for service-gw
- [6ed336e1](https://github.com/appscode-cloud/installer/commit/6ed336e1) Add non-hook ConfigMap to akp-crd-manager so Argo CD runs its hooks (#1394)
- [8d3d8114](https://github.com/appscode-cloud/installer/commit/8d3d8114) Use cluster-profile v0.14.0
- [09b62669](https://github.com/appscode-cloud/installer/commit/09b62669) Install Envoy Gateway CRDs before testing service-gateway in CI (#1393)
- [44235dc0](https://github.com/appscode-cloud/installer/commit/44235dc0) Bump resource-model for restructured ArgoCD options (#1392)
- [b7fac824](https://github.com/appscode-cloud/installer/commit/b7fac824) Use separate pod annotations for platform-api worker (#1391)
- [c13c116e](https://github.com/appscode-cloud/installer/commit/c13c116e) Bump kubedb-ui, platform-ui, cluster-ui, billing-ui to 3.0.0
- [8b98a604](https://github.com/appscode-cloud/installer/commit/8b98a604) Fix CI: skip envoy v1.38.8-ac arm64 check and set enabled for argo-cd/fargocd releases
- [04394fa8](https://github.com/appscode-cloud/installer/commit/04394fa8) Add cadence workflow support for AKP. (#1331)
- [f42f0e66](https://github.com/appscode-cloud/installer/commit/f42f0e66) Add config-syncer-manager OCM addon feature and use config-syncer v1.0.0 (#1390)
- [bf38ac58](https://github.com/appscode-cloud/installer/commit/bf38ac58) Add remove-ace.sh for Flux and fargocd (Argo CD) setups (#1387)
- [393223e4](https://github.com/appscode-cloud/installer/commit/393223e4) Add pgpool settings to ace installer options (#1389)
- [cd618aca](https://github.com/appscode-cloud/installer/commit/cd618aca) Always render EnvoyProxy in service-gateway (#1388)
- [a8a0c1e5](https://github.com/appscode-cloud/installer/commit/a8a0c1e5) Set exporter memory limit and keep unused kubedb CRDs on OpenShift (#1386)
- [65bc95ca](https://github.com/appscode-cloud/installer/commit/65bc95ca) Use panopticon v2026.9.18 (#1385)
- [2bcac57a](https://github.com/appscode-cloud/installer/commit/2bcac57a) Use LoadBalancer Services and Envoy Backend TLS on OpenShift (#1383)
- [12c4e745](https://github.com/appscode-cloud/installer/commit/12c4e745) Pin fargocd chart version in bootstrap-presets (#1384)
- [9badc093](https://github.com/appscode-cloud/installer/commit/9badc093) Tune pgpool config for 2 replicas (#1382)
- [df3278c2](https://github.com/appscode-cloud/installer/commit/df3278c2) Add internal gateway cert SANs only for ca issuer (#1381)
- [2e5bcd02](https://github.com/appscode-cloud/installer/commit/2e5bcd02) Use ghcr.io/voyagermesh/envoy:v1.38.8-ac (#1380)
- [5675b6fe](https://github.com/appscode-cloud/installer/commit/5675b6fe) Order uninstall-ace.sh releases by dependsOn and keep Flux (#1379)
- [901e095a](https://github.com/appscode-cloud/installer/commit/901e095a) Update ace-installer-certified chart dependencies before publishing (#1378)
- [070470fe](https://github.com/appscode-cloud/installer/commit/070470fe) Keep creds out of the bootstrap-presets ClusterChartPreset (#1377)
- [66299242](https://github.com/appscode-cloud/installer/commit/66299242) Check that cred paths stay out of HelmRelease/Feature spec.values (#1376)
- [252db589](https://github.com/appscode-cloud/installer/commit/252db589) Keep raw creds out of HelmRelease spec.values (#1374)
- [8dece12a](https://github.com/appscode-cloud/installer/commit/8dece12a) make gen update-catalog
- [7f4c66fd](https://github.com/appscode-cloud/installer/commit/7f4c66fd) Stop serving legacy ingress-cert once gw-cert exists (#1375)
- [8c782e3b](https://github.com/appscode-cloud/installer/commit/8c782e3b) Prepare for release v2026.10.30 (#1373)
- [fe1d7ed8](https://github.com/appscode-cloud/installer/commit/fe1d7ed8) Prepare for release v2026.11.30 (#1372)



## [appscode-cloud/ui-wizards](https://github.com/appscode-cloud/ui-wizards)

### [v0.39.0](https://github.com/appscode-cloud/ui-wizards/releases/tag/v0.39.0)

- [e77bb46c](https://github.com/appscode-cloud/ui-wizards/commit/e77bb46c3) Prepare for release v0.39.0 (#1202)
- [a00a55df](https://github.com/appscode-cloud/ui-wizards/commit/a00a55dfe) Store custom MSSQL_PID product key in a Secret (#1201)


### [v0.39.1](https://github.com/appscode-cloud/ui-wizards/releases/tag/v0.39.1)

- [0f069b5b](https://github.com/appscode-cloud/ui-wizards/commit/0f069b5bb) Support existing or new auth secret in RotateAuth ops editors (#1221)
- [b2566cc4](https://github.com/appscode-cloud/ui-wizards/commit/b2566cc48) Add point-in-time recovery support to clickhouse editor options (#1213)
- [72410ef5](https://github.com/appscode-cloud/ui-wizards/commit/72410ef5e) remove unwanted backup fields in datastore feature form (#1215)
- [590ad032](https://github.com/appscode-cloud/ui-wizards/commit/590ad032d) fix point in time recovery & additional switch issues (#1214)
- [ed78b76c](https://github.com/appscode-cloud/ui-wizards/commit/ed78b76cc) Allow toggling BackupStorage selection in datastore featureset editor (#1212)
- [bc8a5e8d](https://github.com/appscode-cloud/ui-wizards/commit/bc8a5e8d1) Match ServiceTemplate alias enums with KubeDB backend (#1211)
- [2fbe10bf](https://github.com/appscode-cloud/ui-wizards/commit/2fbe10bfc) Allow selecting BackupStorage for backup and archiver (#1208)
- [0577f505](https://github.com/appscode-cloud/ui-wizards/commit/0577f5053) Add RotateAuth to ops request editors (#1206)
- [4b296e5d](https://github.com/appscode-cloud/ui-wizards/commit/4b296e5d3) Add config-syncer-manager to ocm-hub featureset editor (#1207)
- [bc74c595](https://github.com/appscode-cloud/ui-wizards/commit/bc74c5956) Clear stale spec fields on ops request type change (#1205)
- [99381d20](https://github.com/appscode-cloud/ui-wizards/commit/99381d20e) Add per-retention storage size to TelemetryStack form (#1204)
- [a99c60b6](https://github.com/appscode-cloud/ui-wizards/commit/a99c60b66) Fix ui issues (#1203)



## [appscode/website](https://github.com/appscode/website)

### [v2026.10.30](https://github.com/appscode/website/releases/tag/v2026.10.30)

- [58b65593](https://github.com/appscode/website/commit/58b65593) Prepare for release v2026.10.30 (#223)
- [7be1ef9e](https://github.com/appscode/website/commit/7be1ef9e) Prepare for release v2026.11.30 (#222)



## [kmodules/image-packer](https://github.com/kmodules/image-packer)

### [v2026.10.30](https://github.com/kmodules/image-packer/releases/tag/v2026.10.30)

- [d6c2b59b](https://github.com/kmodules/image-packer/commit/d6c2b59b) Prepare for release v2026.11.30 (#65)



## [kmodules/resource-metadata](https://github.com/kmodules/resource-metadata)

### [v0.51.0](https://github.com/kmodules/resource-metadata/releases/tag/v0.51.0)

- [793a7f1c](https://github.com/kmodules/resource-metadata/commit/793a7f1c1) Prepare for release v0.51.0 (#680)
- [577ca468](https://github.com/kmodules/resource-metadata/commit/577ca468e) Update cluster profile (#679)
- [a3e55cf1](https://github.com/kmodules/resource-metadata/commit/a3e55cf13) Remove deprecated SelfLink assignment (#678)


### [v0.51.1](https://github.com/kmodules/resource-metadata/releases/tag/v0.51.1)

- [d94bf2e5](https://github.com/kmodules/resource-metadata/commit/d94bf2e5a) Add AKP installer chart constant (#681)
- [0922cbeb](https://github.com/kmodules/resource-metadata/commit/0922cbeb5) Add selfhost versions to BootstrapPresets (#675)



## [kubeops/installer](https://github.com/kubeops/installer)

### [v2026.10.30](https://github.com/kubeops/installer/releases/tag/v2026.10.30)

- [9e3fcedd](https://github.com/kubeops/installer/commit/9e3fcedd) Ship FluxCD HelmRelease and HelmRepository CRDs in fargocd chart (#539)
- [829cf629](https://github.com/kubeops/installer/commit/829cf629) Update cve report (#537)
- [01896af2](https://github.com/kubeops/installer/commit/01896af2) Import full OCM hub CRDs in config-syncer-manager and fargocd-manager (#538)
- [484f7321](https://github.com/kubeops/installer/commit/484f7321) Add clusterResourceNamespace to cert-manager-csi-driver-cacerts chart (#534)
- [b9d5c673](https://github.com/kubeops/installer/commit/b9d5c673) Default fargocd Argo CD project to ace (#535)
- [99c8c628](https://github.com/kubeops/installer/commit/99c8c628) Update cve report (#532)
- [ac032adc](https://github.com/kubeops/installer/commit/ac032adc) Keep descriptions in AppBinding and MetricsConfiguration CRDs (#533)
- [725f70b0](https://github.com/kubeops/installer/commit/725f70b0) Update cve report (#530)
- [82eeed94](https://github.com/kubeops/installer/commit/82eeed94) Remove inboxtokenrequests from kube-ui-server view role (#531)
- [65748934](https://github.com/kubeops/installer/commit/65748934) Bump github.com/klauspost/compress from 1.18.1 to 1.18.7 (#528)
- [46c4f74b](https://github.com/kubeops/installer/commit/46c4f74b) Update cve report (#520)
- [b8028d0b](https://github.com/kubeops/installer/commit/b8028d0b) Add config-syncer-manager OCM addon chart (#529)
- [ec2b982d](https://github.com/kubeops/installer/commit/ec2b982d) Prepare for release v2026.10.30 (#527)
- [eda89ba8](https://github.com/kubeops/installer/commit/eda89ba8) Prepare for release v2026.11.30 (#526)



## [kubeops/ui-server](https://github.com/kubeops/ui-server)

### [v0.9.0](https://github.com/kubeops/ui-server/releases/tag/v0.9.0)

- [01b1e767](https://github.com/kubeops/ui-server/commit/01b1e767) Update resource-meta (#462)
- [e90afa37](https://github.com/kubeops/ui-server/commit/e90afa37) Allow all callers to read UI config objects during render (#464)
- [e5beb345](https://github.com/kubeops/ui-server/commit/e5beb345) Authorize render, dashboard and graph reads per object (#460)
- [7ab13a3c](https://github.com/kubeops/ui-server/commit/7ab13a3c) chore: update Go toolchain and dependencies (#458)
- [a32b5a0f](https://github.com/kubeops/ui-server/commit/a32b5a0f) Prepare for release v0.9.0 (#456)



## [kubepack/lib-app](https://github.com/kubepack/lib-app)

### [v0.27.0](https://github.com/kubepack/lib-app/releases/tag/v0.27.0)

- [f1ec23e4](https://github.com/kubepack/lib-app/commit/f1ec23e48) Prepare for release v0.27.0 (#195)




