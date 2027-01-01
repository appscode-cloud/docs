---
layout: docs
menu:
  docsplatform_{{.version}}:
    identifier: rotate-registry-overview
    name: Overview
    parent: selfhost-setup-rotate-registry
    weight: 5
menu_name: docsplatform_{{.version}}
section_menu_id: selfhost-setup
---

# Change the Private Registry

Move a running KubeDB Platform to a new private registry address and login, on the hub and on every connected cluster.

## Before you start

Keep the old address and login working until the last step:

- The registry answers on the **old and new names**, with the same images and charts.
- It accepts the **old and new logins** on both names.
- Neither name contains the other (`registry.example.com` to `new.registry.example.com` does not work).

Platform pods restart several times during the change.

**First check your registry:** it must serve HTTPS with a certificate that is trusted, by a public CA or by your own CA that the platform already uses. If not, [this guide cannot move it](../insecure/).

## Follow these pages in order

1. [Prepare](../prepare/): tools, variables and helper commands.
2. The page for your registry. It sets up the nodes.
   - [Certificate from a public CA](../public-ca/)
   - [Certificate from your own CA](../private-ca/)
3. [Check charts and update pull secrets](../every-cluster/) on every cluster.
4. [Hub cluster](../hub/): the installer.
5. [Spoke clusters](../spoke/).
6. [Imported clusters](../imported/).
7. [Finish](../finish/): restart databases, check, remove the old name, or roll back.

## Changing only one thing

- **Only the password:** create a second user. Set `NEW` to the same value as `OLD`, and write only one entry in the node settings. Skip the database restart, and in the last step remove only the old login.
- **Only the address:** in the last step, keep the login.
