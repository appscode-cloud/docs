---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: selfhost-sign-in-modes
    name: Sign-in Modes
    parent: selfhosted-installer
    weight: 8
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Sign-in Modes

Starting with `v2026.11.15`, a Self-Hosted KubeDB Platform runs in one of three sign-in modes. The mode decides where user accounts and passwords are kept and which sign-in page people see.

* **v1 only** (`v1_only`): The platform keeps its own accounts and passwords and serves its own sign-in page. This is how earlier releases work.
* **Dual** (`dual`): The platform's own accounts remain the source of truth, and [Casdoor](https://casdoor.ai) runs beside them as a second sign-in page. Use this mode as the step between v1 only and v2 only.
* **v2 only** (`v2_only`): People sign in through Casdoor only. Casdoor keeps the passwords and two-factor settings.

Casdoor is an open source identity server. The installer deploys it with the platform, so you do not install it yourself.

Choose the mode in the **AKP Sign-in Mode** option of the installer.

## Defaults

* **New installers** are set to **v2 only**.
* **Existing installers** without a sign-in mode run in **v1 only** until you upgrade or change them. See [What happens on upgrade](#what-happens-on-upgrade).

## Mode comparison

| | v1 only | Dual | v2 only |
|---|---|---|---|
| **Sign-in page** | The platform's own page | Casdoor by default; the platform's own page is still available | Casdoor |
| **Sign-up** | The platform's sign-up page, if registration is enabled | Same as v1 only | No self sign-up. An administrator creates the accounts |
| **Passwords** | Kept, changed and reset in the platform | Kept in the platform, and copied to Casdoor when a user signs in on the platform's own page | Kept, changed and reset in Casdoor |
| **Two-factor authentication (2FA)** | Set up in the platform | Set up in the platform | Authenticator apps and recovery codes are kept in Casdoor |
| **Passkeys and security keys** | Managed by the platform | Managed by the platform | Managed by the platform's new identity service |
| **API tokens** | Created in the platform | Created in the platform | Created in the platform; existing tokens are carried over during the cutover |
| **OAuth2 applications** | Registered in the platform | Registered in the platform | Registered as applications in Casdoor |
| **Login sources** | Configured in the platform | Configured in the platform | Site-wide providers are configured in Casdoor. Organization single sign-on uses the platform's new identity service |
| **Requires Gateway API** | No | Yes | Yes |

> [!NOTE]
> Passkeys and security keys need a domain name. They are not available when the platform is served on an IP address.

> [!NOTE]
> In v2 only, organization single sign-on is turned off by default. Contact [AppsCode support](https://appscode.com/contact/) to turn it on.

## Requirements for Casdoor

Dual and v2 only both run Casdoor, and Casdoor is exposed through the **Gateway API** only. If you choose one of these modes without enabling the Gateway, the installer is rejected. With standard Ingress alone, use v1 only. See [Ingress & Gateway](../common-config/#ingress--gateway).

Users' browsers must be able to reach Casdoor:

| Platform is served on | Casdoor URL | What you need |
|---|---|---|
| A domain, for example `platform.example.com` | `https://casdoor.platform.example.com` | A DNS record for `casdoor.<your domain>` that points to the Gateway |
| An IP address, for example `203.0.113.10` | `https://203.0.113.10:8443` | Port `8443` open, next to `443` |

If you manage DNS yourself, add the Casdoor record along with the platform's record. If you bring your own TLS certificate, make sure it also covers `casdoor.<your domain>`.

## Casdoor admin credentials

In dual and v2 only, the README generated with your installer has two sets of credentials:

* **Site Admin Credentials:** Sign in to KubeDB Platform with these.
* **Casdoor Admin Credentials:** Sign in to Casdoor itself with these, to manage its users, applications and providers. This section lists the Casdoor URL, the organization (`built-in`), the username (`admin`) and a generated password.

The two accounts are separate. Keep both in a safe place.

## Session timeouts

In v2 only, the installer sets these limits:

* **Idle timeout:** 6 hours. A session ends after it has been unused for this long.
* **Absolute timeout:** 24 hours. A session ends this long after sign-in, even when it is in use.

## What happens on upgrade

When you upgrade an installer that is older than `v2026.11.15` to `v2026.11.15` or later:

| Your installer | After the upgrade |
|---|---|
| Gateway enabled, and no mode set or v1 only | Moves to **dual** |
| Ingress only | Not changed |
| Already on dual or v2 only | Not changed |

An installer that moves to dual now runs Casdoor. Before you upgrade, prepare the DNS record or port in [Requirements for Casdoor](#requirements-for-casdoor).

### Signing in after the move to dual

The platform's interface now sends users to the Casdoor sign-in page. Casdoor does not know a user's existing password until that user signs in once on the platform's own page:

```
https://<your platform host>/accounts/user/login
```

Ask every user who has a platform password to sign in there once after the upgrade. Their password is then copied to Casdoor, and the Casdoor page accepts it.

## Moving from dual to v2 only

Moving to v2 only is a planned migration. Do not only change the mode in the installer: the platform does not start in v2 only until the existing identity data has been migrated and archived.

> [!IMPORTANT]
> Contact [AppsCode support](https://appscode.com/contact/) before you start. The support team will check that your installation is ready and guide you through the steps.

At a high level, the move goes like this:

1. **Run in dual.** Give users time to sign in on the platform's own page, so that their passwords and authenticator apps can move to Casdoor.
2. **Migrate and verify.** Accounts, organizations, memberships, teams, custom roles and API tokens are copied, then compared with the originals.
3. **Freeze identity changes.** During a maintenance window, changes to users, teams and credentials are blocked while the last changes are copied.
4. **Switch.** The old identity data is archived, not deleted, and the platform restarts in v2 only.

### What users must set up again

* **Passwords:** Users who did not sign in on the platform's own page while in dual must reset their password.
* **Authenticator apps:** Existing apps keep working once they have been moved. A user whose app cannot be moved must set it up again.
* **Recovery codes:** Old recovery codes stop working. Users get new codes when they set up two-factor authentication again.
* **Security keys:** Passkeys and WebAuthn keys are carried over when the platform is served on a domain. Older U2F keys are not, and must be registered again.
* **OAuth2 applications:** Register them again in Casdoor.
* **Login sources:** Organization sources that use OpenID Connect can be carried over. Others, such as GitHub, Bitbucket and the shared Microsoft sign-in, must be configured again.

### Rolling back

You can return to dual only for a limited time. Rollback is safe until the first identity change made in v2 only, such as a new user, a team change or a new token, because that change does not exist in the archived data. Test sign-in right after the switch, and agree on the rollback window with AppsCode support beforehand.
