---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: account-management-siteadmin-useraccount
    name: User Accounts
    parent: account-management-siteadmin
    weight: 20
menu_name: docsplatform_{{.version}}
section_menu_id: guides
---


# Managing User Accounts

As a site administrator, you can view all registered user accounts and create new ones from the **User Accounts** section.

> **Applies to all sign-in modes**, with a few [differences in `v2_only`](#differences-in-v2_only). See [Sign-in Modes](../../../../selfhost-setup/install/sign-in-modes.md).

## 1. View All Users

![View All User Accounts](../../images/site-admin-user-account-1.png)

Go to **SITE ADMINISTRATION > User Accounts** to see the full list of registered accounts.

- **Total Count:** The page header shows the total number of registered users (e.g., Total: 97).
- **User Details:** Each row shows the user's ID, username, email, activation status, admin status, creation date, and last sign-in.
- **Actions:** Each user has **Edit** and **Delete** buttons. Use **Delete** to move a user to [Deleted Accounts](../delete-account.md), or **Edit** to update their details. A user who belongs to an organization cannot be deleted; remove them from it first.
- **Create:** Click **Create User Account** in the top right to add a new user.

## 2. Create a New User Account

![Create New User Account](../../images/site-admin-user-account-2.png)

Click **Create User Account** to open the new user form.

- **Authentication Source:** Select the login method (e.g., local).
- **Username:** Enter a unique username.
- **Full Name:** Provide the user's full name.
- **Rescue Email:** Enter an email address for account recovery.
- **Password:** Set an initial password for the account.
- **Require Password Change:** Check this option (recommended) to prompt the user to change their password on first login.
- **Create:** Click **Create User Account** to finish.

## Differences in `v2_only`

- **Authentication Source:** Accounts sign in with a password held in Casdoor. You cannot assign another authentication source here.
- **Password:** The password you set here, or later with **Edit**, is saved in Casdoor.
- **Require Password Change:** This option has no effect. Ask the user to change the password in Casdoor.
