---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-insecure
    name: No Trusted Certificate
    parent: selfhost-setup-rotate-registry
    weight: 40
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Registry without a Trusted Certificate

**These registries cannot be moved with this guide.** The platform needs HTTPS with a certificate that it can verify:

| Your registry | What fails |
|---|---|
| Plain HTTP | KubeDB reads images over HTTPS, so it cannot create or update databases, even with the registry listed as insecure. Tested with a registry addressed by DNS name. |
| HTTPS with a self-signed or unknown certificate, and no CA set | Flux cannot download charts. `insecure: true` makes it use plain HTTP; it does not skip certificate checks. |

If you have the CA certificate and the platform already uses it, follow [Your Own CA](../private-ca/). Adding a CA to a platform that has none set is not covered.
