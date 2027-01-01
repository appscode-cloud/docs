---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: account-management-siteadmin-external-authentication-sources
    name: External Authentication Sources
    parent: account-management-siteadmin
    weight: 60
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---


# External Authentication Sources

Site administrators can register the Google Cloud OAuth application that the platform uses for [`Google OAuth` credentials](../../kubernetes/credentials/#google-oauth), which give access to GKE clusters.

This page does not add sign-in providers. To let users sign in with GitHub, Google or another provider, add an OAuth2 source in [Authentication Sources](../authentication-sources.md).

> **Applies to `v1_only` and `dual`.** In `v2_only`, this page is not in the menu, and `Google OAuth` credentials do not work. See [Sign-in Modes](../../../../selfhost-setup/install/sign-in-modes.md).

## Add an External Authentication Source

![Add External Authentication Source](../../images/external-authentication.png)

Go to **SITE ADMINISTRATION > External Authentication Sources** and fill in the form.

- **Provider:** Enter `gcp`.
- **Client ID:** The application Client ID of your Google OAuth client.
- **Client Secret:** The Client Secret of your Google OAuth client.
- **Callback URL:** The URL that Google sends users back to: `https://<your platform host>/accounts/import/oauth2/gcp/callback`.
  - This URL must be registered exactly as an authorized redirect URI of the OAuth client.

Click **Add External Authentication** to save the application.

## How to Obtain Credentials

Before filling in the form, register an OAuth client with Google: go to **Google Cloud Console > APIs & Services > Credentials > Create OAuth Client ID**.

Copy the generated **Client ID** and **Client Secret** from Google and paste them into the form above.
