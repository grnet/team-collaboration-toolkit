# grnet.openproject

The `grnet.openproject.openproject` role runs an explicitly selected release of
the official OpenProject Docker image, with the host's PostgreSQL database and
an Apache or nginx reverse proxy with Let's Encrypt TLS. The playbook must run
`aptiko.general.postgresql` and `aptiko.general.webserver` before this role.

See the [role documentation](https://team-collaboration-toolkit.readthedocs.io/en/latest/openproject/openproject.html)
for variables and an example playbook.
