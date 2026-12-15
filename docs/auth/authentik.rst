=========
authentik
=========

``grnet.auth.authentik`` runs an explicitly selected release of the official
Authentik Docker image. Authentik is an identity provider: it holds the
users, and other applications delegate authentication to it. The role
installs Docker, but uses the host's PostgreSQL, so the database is backed
up with the server's other databases. Run ``aptiko.general.postgresql`` and
``aptiko.general.webserver`` first.

There are two containers, ``authentik-server`` and ``authentik-worker``. The
server listens on ``127.0.0.1:8092`` behind Apache or nginx. Both connect to
PostgreSQL through the Unix socket in ``/var/run/postgresql``. Uploaded files
are stored in ``/var/lib/authentik``. The containers run the database
migrations when they start, and the first start takes a minute or two. Logs go
to the systemd journal; they are also available with, for example,
``docker logs authentik-server``.

The role only installs Authentik. Applications, and sources of users such as
LDAP directories, are configured in Authentik's administration interface.

Example
=======

Define ``postgres_password``, ``authentik_database_password``,
``authentik_secret_key``, ``authentik_admin_password`` and
``authentik_smtp_password`` in vaulted inventory variables. Generate the
secret key with ``openssl rand -hex 64``. For example::

  - hosts: authentik
    become: true
    vars:
      authentik_version: "2026.11.0"
      authentik_fqdn: auth.example.org
      authentik_environment:
        AUTHENTIK_EMAIL__HOST: smtp.example.org
        AUTHENTIK_EMAIL__PORT: "587"
        AUTHENTIK_EMAIL__USE_TLS: "true"
        AUTHENTIK_EMAIL__USERNAME: authentik
        AUTHENTIK_EMAIL__PASSWORD: "{{ authentik_smtp_password }}"
        AUTHENTIK_EMAIL__FROM: auth@example.org
      webserver_type: nginx
      website_letsencrypt_admin: admin@example.org
    roles:
      - aptiko.general.postgresql
      - aptiko.general.webserver
      - grnet.auth.authentik

DNS for the hostname must point to this server. Ports 80 and 443 must be
reachable for Let's Encrypt. Upstream recommends at least 2 CPU cores and
2 GB of RAM.

After the first installation, log in as ``akadmin`` with
``authentik_admin_password``. Then set the administrator's email address.

Inside the containers, ``localhost`` is the container itself, not the host,
so point SMTP to an external relay.

Outposts
========

Authentik can deploy outposts (separate proxy, LDAP and RADIUS services)
automatically, but only if its worker runs as root with access to the Docker
socket, which is equivalent to root access on the host. The role does not
give it this access. If you need an outpost, deploy it manually. Applications
that use OpenID Connect or SAML, and LDAP directories used as sources of
users, do not need one.

Parameters
==========

.. data:: authentik_version

   Required quoted tag of the ``ghcr.io/goauthentik/server`` image, for
   example ``"2026.11.0"``. No default or automatic upgrades. Changing it
   recreates the containers with that release, which migrates the database
   when they start. Back up before upgrading: downgrading is not supported.
   Do not skip major releases (such as ``2026.11``): upgrade to the latest
   version of each one in turn, after reading its release notes.

.. data:: authentik_fqdn

   Required hostname.

.. data:: authentik_ssl

   Website SSL setting, default ``letsencrypt``. ``off`` uses HTTP and is
   intended only for local testing.

.. data:: authentik_database_name
          authentik_database_user
          authentik_database_password

   Database and user default to ``authentik`` and may contain only lowercase
   letters, digits and underscores; the password is required and can have up
   to 99 characters. It must not look like a number (for example ``12e45``),
   because Authentik would convert it to one.

.. data:: authentik_secret_key

   Required random secret of at least 50 characters, used to sign cookies.
   Keep it in Ansible Vault. Changing it logs all users out.

.. data:: authentik_admin_password

   Required password of at least 10 characters for the ``akadmin`` account.
   It is used only when the database is first created; afterwards, change it
   in Authentik.

.. data:: authentik_environment

   Additional environment variables for the containers, default ``{}``. Use it
   for email delivery, as in the example, and for any other setting in the
   upstream `configuration reference
   <https://docs.goauthentik.io/install-config/configuration/>`_. Values must
   be strings, so quote numbers and booleans. Authentik converts values that
   look like numbers, so avoid passwords such as ``12e45``. These override the variables
   that the role sets.

Backups
=======

Back up the Authentik database, ``/var/lib/authentik`` and the vaulted
inventory secrets together.

Verification
============

From the repository root, run the local validation tests::

  ANSIBLE_LOCAL_TEMP=/tmp/ansible python -m unittest discover -s ansible-collections/grnet/auth/roles/authentik/tests

After deployment, run ``roles/authentik/tests/smoke.yml`` with the normal
inventory variables to check the website and both containers.
