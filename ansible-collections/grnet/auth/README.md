# grnet.auth

The `grnet.auth.keycloak` role installs an explicitly selected release of
Keycloak, with the host's PostgreSQL database and an Apache or nginx reverse
proxy with Let's Encrypt TLS. The playbook must run
`aptiko.general.postgresql` and `aptiko.general.webserver` before this role.

See the [role documentation](https://team-collaboration-toolkit.readthedocs.io/en/latest/auth/keycloak.html)
for variables and an example playbook.
