---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: account-management-accesstokens
    name: Tokens
    parent: account-management
    weight: 50
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---


# Managing Tokens

Manage your access and NATS tokens to securely connect external applications and services to your account.

> **Token types depend on the sign-in mode.** In `v1_only` and `dual`, the tokens you create here have full access to your account. In `v2_only`, new tokens are scoped to the permissions you pick. See [Sign-in Modes](../../../selfhost-setup/install/sign-in-modes.md).

## Access and Overview

![Tokens Overview](../images/token-1.png)

Go to **USER SETTINGS > Tokens** to manage your credentials.

- **Manage Access Tokens:** View existing tokens, their expiration dates, and recent activity.
- **Actions:** Use the search bar to find tokens or click **Delete** to remove them.
- **NATS Tokens:** Located at the bottom, these manage UI features and AppsCode licenses.

## Generate a New Access Token

![Generate New Token](../images/token-2.png)

Click **Generate Token** to create a new credential.

- **Name:** Give your token a descriptive label.
- **Expiration:** Select an **Expire Date** using the calendar icon.
- **Generate:** Click the green **Generate** button.
- **Note:** In `v1_only` and `dual`, a token grants full access to your account.

### Scoped tokens in `v2_only`

In `v2_only`, the form also asks what the token may do:

- **Organization:** Select the organization the token works in.
- **Permissions:** Pick at least one permission. The list shows the permissions you hold in that organization.
- **Expiry:** Choose 7 days, 30 days, 90 days, 1 year or **No expiration**.

A request made with the token succeeds only if both you and the token are allowed to do it. For example, if you can edit clusters but the token only has permission to view them, the token cannot change a cluster. If you later lose a permission, the token can no longer use it.

A scoped token cannot manage your personal settings, credentials, tokens or sessions.

## Token Types

| Token | Starts with | Belongs to | Access |
|-------|-------------|------------|--------|
| Personal token | `akp_pat_` | You | The permissions in its scope, as long as you also hold them |
| Organization robot token | `akp_bot_` | An organization | View or edit access to the organization's clusters, as set in its scope |
| Token created in `v1_only` or `dual` | No prefix (40 hexadecimal characters) | You | Full access to your account |

- **Organization robot tokens** are for automation that should not depend on one person's account. They always have a scope. There is no page for them in the UI; they are created through the API.
- **Tokens created in `v1_only` or `dual`** keep their full access and keep working after they are migrated to `v2_only`. Replace them with scoped tokens where you can.

## Secure Your Token

![Token Created Successfully](../images/token-3.png)

A success banner will confirm the token is created.

- ⚠️ **Copy Immediately:** Use the **Copy Token** link to save your credential now.
- **Privacy:** For security, the token string **will never be shown again** after you leave this page
