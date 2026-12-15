# grnet.auth

The `grnet.auth.authentik` role runs an explicitly selected release of the
official Authentik Docker image, with the host's PostgreSQL database and an
Apache or nginx reverse proxy with Let's Encrypt TLS. The playbook must run
`aptiko.general.postgresql` and `aptiko.general.webserver` before this role.

See the [role documentation](https://team-collaboration-toolkit.readthedocs.io/en/latest/auth/authentik.html)
for variables and an example playbook.
