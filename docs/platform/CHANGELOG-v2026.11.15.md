---
title: Changelog | AKP
description: Changelog
menu:
  docs_{{.version}}:
    identifier: changelog-akp-v2026.11.15
    name: Changelog-v2026.11.15
    parent: welcome
    weight: 20261115
product_name: akp
menu_name: docs_{{.version}}
section_menu_id: welcome
url: /docs/{{.version}}/welcome/changelog-v2026.11.15/
aliases:
  - /docs/{{.version}}/CHANGELOG-v2026.11.15/
---

# AKP v2026.11.15 (2026-12-29)


## [appscode-cloud/b3](https://github.com/appscode-cloud/b3)

### [v2026.11.15](https://github.com/appscode-cloud/b3/releases/tag/v2026.11.15)

- [7b650573](https://github.com/appscode-cloud/b3/commit/7b650573ac) Fix password migrations on databases missing newer ac_user columns (#1823)
- [222b86c2](https://github.com/appscode-cloud/b3/commit/222b86c2d9) akp.dbaas.v2: a database says which availability zone it runs in (#1824)
- [2bf868e3](https://github.com/appscode-cloud/b3/commit/2bf868e374) akp.dbaas.v2: a database without a disk has no storage (#1821)
- [79d3b93a](https://github.com/appscode-cloud/b3/commit/79d3b93af0) Ask OpenFGA about a scoped API token as well as its owner (#1818)
- [c0d8369b](https://github.com/appscode-cloud/b3/commit/c0d8369b2f) Upgrade ace-cache Redis to 7.2.17 during upgrade (#1820)
- [95a5ca5f](https://github.com/appscode-cloud/b3/commit/95a5ca5f15) Bind system outage list filters as query parameters (#1819)
- [1c9abe89](https://github.com/appscode-cloud/b3/commit/1c9abe89e4) Enable kubestash-opscenter by default on new hubs (#1817)
- [55ed8536](https://github.com/appscode-cloud/b3/commit/55ed85364c) Report failed log backups in platform backup status (#1816)
- [860400fc](https://github.com/appscode-cloud/b3/commit/860400fcaf) Fix installer golden test for v2_only sign-in default (#1815)
- [8b948d7c](https://github.com/appscode-cloud/b3/commit/8b948d7c14) Give the consoles' NATS addresses their port (#1814)
- [097221d7](https://github.com/appscode-cloud/b3/commit/097221d75a) Enroll the clusters that join a hub as OCM spokes in the Trust Console (#1811)
- [2996e675](https://github.com/appscode-cloud/b3/commit/2996e67565) Take the config-syncer license in the offline cluster import (#1813)
- [c6a9924c](https://github.com/appscode-cloud/b3/commit/c6a9924c11) Fetch the console licenses separately on AKP_Plus (#1807)
- [18f9c8b2](https://github.com/appscode-cloud/b3/commit/18f9c8b2f4) Allow sign-in to return to the UIs' dev servers in the local v2 setup (#1810)
- [18a2d844](https://github.com/appscode-cloud/b3/commit/18a2d844bd) Update deps
- [65b94e17](https://github.com/appscode-cloud/b3/commit/65b94e17dc) Enroll the clusters AKP imports in the Trust Console (#1806)
- [62508390](https://github.com/appscode-cloud/b3/commit/6250839006) Keep the embedded consoles' iam in AKP's database (prefixed tc_/kp_) and OpenFGA (#1805)
- [629030f0](https://github.com/appscode-cloud/b3/commit/629030f026) AKP sign-in mode: v2_only for new installers, dual for old v1 installers on upgrade (#1804)
- [37b66c4c](https://github.com/appscode-cloud/b3/commit/37b66c4cf8) Do not install Flux kustomize-controller when importing a cluster (#1790)
- [e09029a7](https://github.com/appscode-cloud/b3/commit/e09029a7d6) Update dependencies to support the OpenFGA language package (#1735)
- [83212032](https://github.com/appscode-cloud/b3/commit/8321203281) Send CAPI operation logs to NATS in-cluster (#1797)
- [b19d91e0](https://github.com/appscode-cloud/b3/commit/b19d91e059) Require import permission on v1 cluster check and validate (#1791)
- [990e99b7](https://github.com/appscode-cloud/b3/commit/990e99b7cf) fix(setting): retry config-syncer subscribe while the consumer is still bound (#1803)
- [9649f062](https://github.com/appscode-cloud/b3/commit/9649f062bb) feat(dbaas): backup sessions and cron schedules, and create settings, in akp.dbaas.v2 (#1773)
- [303e933a](https://github.com/appscode-cloud/b3/commit/303e933a6c) Fix v2_only mode gaps for local setup (#1782)
- [1811b829](https://github.com/appscode-cloud/b3/commit/1811b8292e) Create image pull secrets on OCM-imported and add-as-spoke clusters (#1802)
- [4dd5c9ab](https://github.com/appscode-cloud/b3/commit/4dd5c9abb4) Wait for the applied OpenFGA model in the worker
- [1f0e36af](https://github.com/appscode-cloud/b3/commit/1f0e36af11) Use iam whose authz rule reserves nothing, and fix the installer golden test (#1801)
- [e05a69ab](https://github.com/appscode-cloud/b3/commit/e05a69ab35) Wait for the applied OpenFGA model in the setup job
- [ff68f27b](https://github.com/appscode-cloud/b3/commit/ff68f27b9e) Use iam without token_ok (iam#55) (#1800)
- [e1eb98d0](https://github.com/appscode-cloud/b3/commit/e1eb98d001) Run the Trust Console in AKP as the control plane for its agents (#1799)
- [675e0f73](https://github.com/appscode-cloud/b3/commit/675e0f733a) Decide every check in OpenFGA, and sync iam's tables to it by mode (#1798)
- [70ab28bb](https://github.com/appscode-cloud/b3/commit/70ab28bb5d) Return an error instead of panicking when OpenFGA is not configured (#1792)
- [f17984e6](https://github.com/appscode-cloud/b3/commit/f17984e68b) Turn the Patch Console on with the kubepatch-enterprise license feature
- [49cc559f](https://github.com/appscode-cloud/b3/commit/49cc559f5b) Use lib-selfhost to generate ace values for the Patch Console served by b3
- [9d7757d7](https://github.com/appscode-cloud/b3/commit/9d7757d77f) Add TrustConsole and KubePatch product line to contract (#1786)
- [e714bb66](https://github.com/appscode-cloud/b3/commit/e714bb66de) Fix the init panic from patch-console's copy of AKP's protos (#1789)
- [770ac7cc](https://github.com/appscode-cloud/b3/commit/770ac7cc38) Serve the Patch Console under a patchconsole-enterprise license (#1788)
- [a11d6aa9](https://github.com/appscode-cloud/b3/commit/a11d6aa942) Return the product line and whether Inbox is enabled in branding (#1787)
- [80a3fe71](https://github.com/appscode-cloud/b3/commit/80a3fe71e7) Make dummy billing data generation configurable through a YAML (#1758)
- [c1cb2fe0](https://github.com/appscode-cloud/b3/commit/c1cb2fe0b3) Serve the Trust Console under a trustconsole-enterprise license (#1785)
- [ba388fec](https://github.com/appscode-cloud/b3/commit/ba388fec99) Serve iam's EmailService in v2_only (#1776)
- [13adc39e](https://github.com/appscode-cloud/b3/commit/13adc39e96) Set NATS cookies on v2_only hosted sign-in (#1781)
- [65b274ca](https://github.com/appscode-cloud/b3/commit/65b274ca04) Add v2 and dual modes to make setup with a compose stack (#1777)
- [323f9125](https://github.com/appscode-cloud/b3/commit/323f91256b) Serve CDN assets from /cdn (#1780)
- [49588e0e](https://github.com/appscode-cloud/b3/commit/49588e0e9b) Generate installer admin passwords that pass the password rule (#1779)
- [7d4b8896](https://github.com/appscode-cloud/b3/commit/7d4b88961c) Add consoleHost support (#1778)
- [98ab3d59](https://github.com/appscode-cloud/b3/commit/98ab3d5992) Let the v2 installer service pick an installer version (#1775)
- [c0667f3a](https://github.com/appscode-cloud/b3/commit/c0667f3a3b) Answer ResourceService objects as JSON, not base64 (#1774)
- [d77f6d56](https://github.com/appscode-cloud/b3/commit/d77f6d569f) Make iam session idle and absolute timeouts configurable (#1772)
- [63236560](https://github.com/appscode-cloud/b3/commit/632365609d) Answer the AKP mode in branding (#1769)
- [c5604bfd](https://github.com/appscode-cloud/b3/commit/c5604bfd14) Create the default project of an account AKP inserts into iam (#1768)
- [afc1269f](https://github.com/appscode-cloud/b3/commit/afc1269f3a) update iam
- [f15cfc3e](https://github.com/appscode-cloud/b3/commit/f15cfc3eed) Use the existing Argo CD's built-in in-cluster destination instead of registering a Secret (#1763)
- [c905de2c](https://github.com/appscode-cloud/b3/commit/c905de2c50) Make the admin, the site administration org and the self-import in v2_only setup (#1762)
- [809a49a1](https://github.com/appscode-cloud/b3/commit/809a49a1ef) Pin connect-rest to v0.1.0 (#1765)
- [005a6e1e](https://github.com/appscode-cloud/b3/commit/005a6e1ec9) Use connectrpc.com/validate for request validation (#1766)
- [fe97c6fb](https://github.com/appscode-cloud/b3/commit/fe97c6fbd3) Bump casdoor to v4.29.0-fe518dca in the v2only stack and docs (#1764)
- [c2669086](https://github.com/appscode-cloud/b3/commit/c2669086fb) Turn off iam WebAuthn when b3 is served on an IP address (#1759)
- [f92eb865](https://github.com/appscode-cloud/b3/commit/f92eb865c5) Serve teams, NATS and Rancher tokens in v2_only and add a v2_only dev stack (#1761)
- [f9285d76](https://github.com/appscode-cloud/b3/commit/f9285d7602) Re-record installer golden responses for the new installer options (#1760)
- [42cfaade](https://github.com/appscode-cloud/b3/commit/42cfaadebf) Update installer and lib-selfhost for ProductLine and AKP modes
- [fb1b9d03](https://github.com/appscode-cloud/b3/commit/fb1b9d0362) Public REST API for the AKP v2 services (vanguard, token-only) (#1757)
- [dc45cce9](https://github.com/appscode-cloud/b3/commit/dc45cce9dc) Populate cluster name from contract when missing in site-info and remove zero-usage entries from trail usage list (#1756)
- [d954e3f1](https://github.com/appscode-cloud/b3/commit/d954e3f198) Add inactive threshold to per-user notification consumers (#1749)
- [029fb172](https://github.com/appscode-cloud/b3/commit/029fb172d1) Add AKP v2 API (ConnectRPC) with v1 routes as adapters over it (#1497)
- [7401b234](https://github.com/appscode-cloud/b3/commit/7401b23434) Reduce NATS load from licensed user registration (#1750)
- [8e9f2b12](https://github.com/appscode-cloud/b3/commit/8e9f2b127e) Prepare for release v2026.11.15 (#1729) (#1730)



## [appscode-cloud/installer](https://github.com/appscode-cloud/installer)

### [v2026.11.15](https://github.com/appscode-cloud/installer/releases/tag/v2026.11.15)

- [70f2d27b](https://github.com/appscode-cloud/installer/commit/70f2d27b) Publish iam_api_token_permission to outbox-syncer (#1486)
- [a3087d0d](https://github.com/appscode-cloud/installer/commit/a3087d0d) Lower KEDA HTTP add-on CPU requests to 50m (#1492)
- [6a2207b2](https://github.com/appscode-cloud/installer/commit/6a2207b2) Use Redis 7.2.17 for ace-cache (#1491)
- [84c02939](https://github.com/appscode-cloud/installer/commit/84c02939) Fix Kyverno private registry overrides lost to duplicate keys (#1488)
- [52f579ff](https://github.com/appscode-cloud/installer/commit/52f579ff) Use a Vault that can verify databases with TLS (#1485)
- [eceaa62d](https://github.com/appscode-cloud/installer/commit/eceaa62d) Use pgoutbox v0.0.5 in ace (#1487)
- [d9afd8a0](https://github.com/appscode-cloud/installer/commit/d9afd8a0) Show Backup Overview in the KubeDB UI (#1484)
- [6391e68d](https://github.com/appscode-cloud/installer/commit/6391e68d) Add kubestash-opscenter feature (#1483)
- [b77f3514](https://github.com/appscode-cloud/installer/commit/b77f3514) Give each Trust Console cluster its own session CA and Vault (#1482)
- [37545d53](https://github.com/appscode-cloud/installer/commit/37545d53) Use license-proxyserver v0.1.3
- [2468899b](https://github.com/appscode-cloud/installer/commit/2468899b) Use catalog-manager v0.16.0 (#1480)
- [be94c24b](https://github.com/appscode-cloud/installer/commit/be94c24b) Document per-console license fetch on AKP_Plus (#1477)
- [18a65e1d](https://github.com/appscode-cloud/installer/commit/18a65e1d) Turn off voyager's licence ClusterRoles in the voyager feature (#1476)
- [0ad6e827](https://github.com/appscode-cloud/installer/commit/0ad6e827) Let kube-ui-server own the shared licence ClusterRoles (#1473)
- [35457946](https://github.com/appscode-cloud/installer/commit/35457946) Use ui-wizards arnob-pin (#1475)
- [c20bb01f](https://github.com/appscode-cloud/installer/commit/c20bb01f) Keep the consoles' tables in b3's database, prefixed, and publish their iam (#1474)
- [95f6df90](https://github.com/appscode-cloud/installer/commit/95f6df90) Make the ace chart's raw NATS port (4222) opt-in (#1460)
- [25e9c8fb](https://github.com/appscode-cloud/installer/commit/25e9c8fb) Turn off Flux kustomize-controller in the flux2 and fluxcd-manager features (#1455)
- [b4bf4c2e](https://github.com/appscode-cloud/installer/commit/b4bf4c2e) Set BackupStorage runtimeSettings for KubeStash on OpenShift (#1472)
- [00db2a74](https://github.com/appscode-cloud/installer/commit/00db2a74) Use catalog-manager v0.15.0, outbox-syncer v0.7.0, mirror trust-console (#1471)
- [5d3c0ec8](https://github.com/appscode-cloud/installer/commit/5d3c0ec8) Move the console charts here, drop the standalone hubs, fix verify-catalog (#1470)
- [b9224697](https://github.com/appscode-cloud/installer/commit/b9224697) Drop the migrate init container from platform-api in v2_only (#1463)
- [dedeaea7](https://github.com/appscode-cloud/installer/commit/dedeaea7) Let the installer set Casdoor's and the console UIs' subchart values again (#1469)
- [bde52444](https://github.com/appscode-cloud/installer/commit/bde52444) Pull the reloader image through image.proxies (#1468)
- [0be2a98f](https://github.com/appscode-cloud/installer/commit/0be2a98f) Pull billing and ace gateway images from the private registry (#1467)
- [9dbf2b62](https://github.com/appscode-cloud/installer/commit/9dbf2b62) Connect the Trust Console hub to per-cluster agents (#1464)
- [418bb873](https://github.com/appscode-cloud/installer/commit/418bb873) Use kubedb, kubestash, kubedb-opscenter v2026.12.15; fix TestDefaultValues (#1465)
- [e2d012c1](https://github.com/appscode-cloud/installer/commit/e2d012c1) Run pgoutbox and outbox-syncer in v2_only: they write OpenFGA's tuples from iam's tables (#1466)
- [56fcc779](https://github.com/appscode-cloud/installer/commit/56fcc779) Install OpenFGA on every product line and akp mode, like NATS (#1461)
- [b0658524](https://github.com/appscode-cloud/installer/commit/b0658524) Run KubePatch like TrustConsole: v2_only with the Patch Console served by b3 (#1458)
- [ce8979ed](https://github.com/appscode-cloud/installer/commit/ce8979ed) Leave the patch console's route without hostnames on an IP
- [07794c7f](https://github.com/appscode-cloud/installer/commit/07794c7f) Serve the Patch Console from b3 in the ace chart (#1453)
- [c46448d2](https://github.com/appscode-cloud/installer/commit/c46448d2) Use fargocd and sidekick v2026.12.9
- [dc996b04](https://github.com/appscode-cloud/installer/commit/dc996b04) Use inbox-ui v0.1.0
- [ba4ea9c9](https://github.com/appscode-cloud/installer/commit/ba4ea9c9) Write the product line into b3's app.ini (#1452)
- [0f31d4ef](https://github.com/appscode-cloud/installer/commit/0f31d4ef) Fix fresh installs: GatewayConfig CRD with extraDNSNames, empty Trust Console settings (#1451)
- [5c12b3bb](https://github.com/appscode-cloud/installer/commit/5c12b3bb) Serve the Trust Console from b3 in the ace chart (#1450)
- [686f72bd](https://github.com/appscode-cloud/installer/commit/686f72bd) Route /cdn to platform-api for in-cluster UI assets (#1449)
- [bda2e711](https://github.com/appscode-cloud/installer/commit/bda2e711) Add consoleHost for the console hostname (#1448)
- [07966c2b](https://github.com/appscode-cloud/installer/commit/07966c2b) Reference the gateway CA through a ConfigMap in BackendTLSPolicy for ca/external issuers (#1447)
- [4974c074](https://github.com/appscode-cloud/installer/commit/4974c074) Keep people signed in and brand Casdoor's sign-in pages (#1446)
- [882577b0](https://github.com/appscode-cloud/installer/commit/882577b0) Add platform-opscenter.enabled to ace values (#1445)
- [2277ebb4](https://github.com/appscode-cloud/installer/commit/2277ebb4) Run the UIs' appVersion in every AKP mode, drop v1OnlyImageTag (#1444)
- [cccf691f](https://github.com/appscode-cloud/installer/commit/cccf691f) Wait for Postgres and create the Casdoor database before Casdoor starts; Update grafana-tools (#1443)
- [354df575](https://github.com/appscode-cloud/installer/commit/354df575) Run b3 setup as ace's setup Job in AKP v2_only (#1442)
- [eaaa8efa](https://github.com/appscode-cloud/installer/commit/eaaa8efa) Let Gateways validate client certificates against the gateway CA (#1431)
- [99f822dc](https://github.com/appscode-cloud/installer/commit/99f822dc) Reference the ACME CA through a ConfigMap in BackendTLSPolicy (#1439)
- [d8b2d87a](https://github.com/appscode-cloud/installer/commit/d8b2d87a) ace: serve iam's hosted sign-in under /accounts/iam (#1438)
- [85f1c20e](https://github.com/appscode-cloud/installer/commit/85f1c20e) Discard backup session and snapshot in billing processor monitor
- [7a9b962e](https://github.com/appscode-cloud/installer/commit/7a9b962e) Bump casdoor to v4.29.0-fe518dca (#1440)
- [ac8cdefd](https://github.com/appscode-cloud/installer/commit/ac8cdefd) Refuse pgoutbox and outbox-syncer in AKP v2_only (#1437)
- [60e836a3](https://github.com/appscode-cloud/installer/commit/60e836a3) platform-api: give the v2_only init steps the setup Job's NATS creds and env (#1436)
- [84c86de4](https://github.com/appscode-cloud/installer/commit/84c86de4) ace: ProductLine and AKP modes with Casdoor (phase 1: AKP line; phase 2: TrustConsole, KubePatch, AKP_Plus) (#1435)
- [f2426c37](https://github.com/appscode-cloud/installer/commit/f2426c37) Fix CI: akp-prereqs chart doc, regenerate, catalog learn-ui, license headers, ui-wizards v0.40.1 (#1433)
- [a84a1544](https://github.com/appscode-cloud/installer/commit/a84a1544) Use Go 1.27, k8s 1.37 & debian:13 (#1434)
- [a1fde4ab](https://github.com/appscode-cloud/installer/commit/a1fde4ab) Remove Firebase settings and serve learn from an in-cluster learn-ui chart (#1400)
- [286411b4](https://github.com/appscode-cloud/installer/commit/286411b4) AKP v2 demo: the ace chart in v2_only on a single-node k3s (Voyager Gateway, Casdoor, NATS operator mode) (#1432)
- [f01d8c00](https://github.com/appscode-cloud/installer/commit/f01d8c00) Product lines: TrustConsole and KubePatch next to AKP, console charts, AKP modes for the UI images (#1430)
- [d945f076](https://github.com/appscode-cloud/installer/commit/d945f076) Add patch-console-agent, trivy-operator and kube-bench features (#1424)
- [c7670241](https://github.com/appscode-cloud/installer/commit/c7670241) Update ui charts to 3.1.0
- [2ecc4f5f](https://github.com/appscode-cloud/installer/commit/2ecc4f5f) Prepare for release v2026.11.15 (#1408) (#1409)



## [appscode-cloud/ui-wizards](https://github.com/appscode-cloud/ui-wizards)

### [v0.40.0](https://github.com/appscode-cloud/ui-wizards/releases/tag/v0.40.0)

- [42d7d4f2](https://github.com/appscode-cloud/ui-wizards/commit/42d7d4f2d) Prepare for release v0.40.0 (#1210)



## [appscode/website](https://github.com/appscode/website)

### [v2026.11.15](https://github.com/appscode/website/releases/tag/v2026.11.15)

- [0a473e11](https://github.com/appscode/website/commit/0a473e11) Update assets
- [8188b8f8](https://github.com/appscode/website/commit/8188b8f8) Add Ceph support service page (#224)



## [kmodules/image-packer](https://github.com/kmodules/image-packer)

### [v2026.11.15](https://github.com/kmodules/image-packer/releases/tag/v2026.11.15)

- [702e4ab7](https://github.com/kmodules/image-packer/commit/702e4ab7) Prepare for release v2026.11.15 (#66)



## [kmodules/resource-metadata](https://github.com/kmodules/resource-metadata)

### [v0.52.0](https://github.com/kmodules/resource-metadata/releases/tag/v0.52.0)

- [f595e8f9](https://github.com/kmodules/resource-metadata/commit/f595e8f92) Prepare for release v0.52.0 (#684)
- [650d7d49](https://github.com/kmodules/resource-metadata/commit/650d7d498) Add namespace to HelmRelease (#683)
- [4fb5b819](https://github.com/kmodules/resource-metadata/commit/4fb5b8194) Add RotateAuth action to KubeDB resource editors (#682)


### [v0.52.1](https://github.com/kmodules/resource-metadata/releases/tag/v0.52.1)

- [da643898](https://github.com/kmodules/resource-metadata/commit/da6438980) Clean up deps (#686)
- [b33acf7f](https://github.com/kmodules/resource-metadata/commit/b33acf7f4) Add FeatureSet icons (#685)



## [kubeops/installer](https://github.com/kubeops/installer)

### [v2026.11.15](https://github.com/kubeops/installer/releases/tag/v2026.11.15)

- [be066e5e](https://github.com/kubeops/installer/commit/be066e5e) Update pgoutbox to v0.0.5 (#570)
- [2f6b4e64](https://github.com/kubeops/installer/commit/2f6b4e64) Let one chart own the shared license ClusterRoles (#569)
- [377e8c6f](https://github.com/kubeops/installer/commit/377e8c6f) Update cve report (#567)
- [431dbc1d](https://github.com/kubeops/installer/commit/431dbc1d) Update cve report (#566)
- [e58ff925](https://github.com/kubeops/installer/commit/e58ff925) Update cve report (#564)
- [74551974](https://github.com/kubeops/installer/commit/74551974) Update fargo & sidekick chart to v2026.12.9
- [7f5c27ad](https://github.com/kubeops/installer/commit/7f5c27ad) fargocd: narrow secret/configmap RBAC to get; gate services on namespace discovery (#562)
- [5bd5dd3f](https://github.com/kubeops/installer/commit/5bd5dd3f) Update cve report (#563)
- [14f0e4d8](https://github.com/kubeops/installer/commit/14f0e4d8) Update cve report (#561)
- [b9baf04a](https://github.com/kubeops/installer/commit/b9baf04a) Update cve report (#560)
- [dafc932b](https://github.com/kubeops/installer/commit/dafc932b) Update cve report (#559)
- [560fb130](https://github.com/kubeops/installer/commit/560fb130) Update cve report (#558)
- [4563e2ff](https://github.com/kubeops/installer/commit/4563e2ff) Lower core.k8s.appscode.com APIService priority below OpenShift's project group (#556)
- [e958dbe2](https://github.com/kubeops/installer/commit/e958dbe2) Update cve report (#555)
- [9a237856](https://github.com/kubeops/installer/commit/9a237856) Update cve report (#554)
- [80e4e2e9](https://github.com/kubeops/installer/commit/80e4e2e9) Update cve report (#552)
- [f6781886](https://github.com/kubeops/installer/commit/f6781886) Update cve report (#551)
- [1ffe91d5](https://github.com/kubeops/installer/commit/1ffe91d5) Update cve report (#550)
- [13dc3957](https://github.com/kubeops/installer/commit/13dc3957) Update cve report (#549)
- [f02d2b01](https://github.com/kubeops/installer/commit/f02d2b01) Update cve report (#548)
- [d63e7b22](https://github.com/kubeops/installer/commit/d63e7b22) Update cve report (#547)
- [ac6e83dd](https://github.com/kubeops/installer/commit/ac6e83dd) Update cve report (#546)
- [17bc26d8](https://github.com/kubeops/installer/commit/17bc26d8) Update cve report (#545)
- [e3670499](https://github.com/kubeops/installer/commit/e3670499) Update cve report (#544)
- [5a2119e8](https://github.com/kubeops/installer/commit/5a2119e8) Update cve report (#542)
- [a8cc814a](https://github.com/kubeops/installer/commit/a8cc814a) Prepare for release v2026.11.15 (#536)
- [bc995f86](https://github.com/kubeops/installer/commit/bc995f86) Give scanner kine a writable /tmp and bump kine to v0.14.14 (#541)
- [b8d30e3d](https://github.com/kubeops/installer/commit/b8d30e3d) Update cve report (#540)



## [kubeops/ui-server](https://github.com/kubeops/ui-server)

### [v0.10.0](https://github.com/kubeops/ui-server/releases/tag/v0.10.0)

- [528a6a3e](https://github.com/kubeops/ui-server/commit/528a6a3e) Update resource-metadata (#467)
- [3a5ca9d6](https://github.com/kubeops/ui-server/commit/3a5ca9d6) Trust console & backup overview
- [98b6f2fa](https://github.com/kubeops/ui-server/commit/98b6f2fa) Update deps
- [26bbde85](https://github.com/kubeops/ui-server/commit/26bbde85) Add trust console profile
- [b1e9966c](https://github.com/kubeops/ui-server/commit/b1e9966c) Keep serving when the platform identity API fails (#465)
- [f5a0c791](https://github.com/kubeops/ui-server/commit/f5a0c791) Prepare for release v0.10.0 (#463)



## [kubepack/lib-app](https://github.com/kubepack/lib-app)

### [v0.28.0](https://github.com/kubepack/lib-app/releases/tag/v0.28.0)

- [08fcd4e3](https://github.com/kubepack/lib-app/commit/08fcd4e35) Prepare for release v0.28.0 (#200)
- [8a7ce8ac](https://github.com/kubepack/lib-app/commit/8a7ce8ac8) Update for release ACE@v2026.10.30 (#196)




