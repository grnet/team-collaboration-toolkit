========
keycloak
========

``grnet.auth.keycloak`` installs an explicitly selected release of Keycloak.
Keycloak is an identity provider: it holds the users, and other applications
delegate authentication to it. The role uses the host's PostgreSQL, so the
database is backed up with the server's other databases. Run
``aptiko.general.postgresql`` and ``aptiko.general.webserver`` first.

Keycloak is unpacked in ``/opt/keycloak/<version>``, uses the operating
system's Java, and runs as the systemd service ``keycloak``. Its settings are
in ``/etc/opt/keycloak/environment``. It listens only on ``127.0.0.1:8093``,
behind Apache or nginx, and connects to PostgreSQL on ``127.0.0.1:5432``. It
keeps all its data in the database. It creates or migrates the database when
it starts, and the first start takes about a minute. To see the logs, use
``journalctl -u keycloak``.

The role needs Debian 12 or Ubuntu 24.04, or later, because Keycloak needs
Java 17 or later.

The role only installs Keycloak. Realms, applications, email delivery, and
sources of users such as LDAP directories, are configured in Keycloak's admin
console.

Example
=======

Define ``postgres_password``, ``keycloak_database_password`` and
``keycloak_admin_password`` in vaulted inventory variables. For example::

  - hosts: keycloak
    become: true
    vars:
      keycloak_version: "26.8.4"
      keycloak_fqdn: auth.example.org
      keycloak_admin_allowed_addresses:
        - 192.0.2.0/24
        - 2001:db8::/32
      webserver_type: nginx
      website_letsencrypt_admin: admin@example.org
    roles:
      - aptiko.general.postgresql
      - aptiko.general.webserver
      - grnet.auth.keycloak

DNS for the hostname must point to this server. Ports 80 and 443 must be
reachable for Let's Encrypt. Keycloak may use up to about 2 GB of RAM.

After the first installation, log in to ``https://auth.example.org/admin/`` as
``temp-admin`` with ``keycloak_admin_password``. This account is meant to be
temporary: create a permanent administrator in the ``master`` realm, give it
the ``admin`` role, log in with it, and delete ``temp-admin``. Then create
another realm for the users; use ``master`` only for administrators.

Access to the admin console
===========================

As Keycloak recommends, only ``/realms/``, ``/resources/`` and
``/.well-known/`` are public. Everything else, including the admin console and
API (``/admin/``), and the ``master`` realm (``/realms/master/``), is
accessible only from ``keycloak_admin_allowed_addresses`` and from the server
itself. This also applies to the administrators of other realms.

If your address is not in the list, connect through the server with a SOCKS
proxy::

  ssh -D 1080 auth.example.org

Then configure a browser to use the SOCKS 5 proxy ``localhost:1080``, also for
DNS, and visit ``https://auth.example.org/admin/``.

Parameters
==========

.. data:: keycloak_version

   Required quoted Keycloak release, for example ``"26.8.4"``, which is the
   oldest that the role accepts. No default or automatic upgrades. Changing it
   installs that release and restarts Keycloak, which migrates the database
   when it starts. The old release stays in ``/opt/keycloak`` until you delete
   it.
   Read the `upgrading guide <https://www.keycloak.org/docs/latest/upgrading/>`_
   and back up the database first: an older release cannot use a migrated
   database.

.. data:: keycloak_fqdn

   Required hostname.

.. data:: keycloak_ssl

   Website SSL setting, default ``letsencrypt``. ``off`` uses HTTP and is
   intended only for local testing.

.. data:: keycloak_database_name
          keycloak_database_user
          keycloak_database_password

   Database and user default to ``keycloak`` and may contain only lowercase
   letters, digits and underscores; the password is required.

.. data:: keycloak_admin_password

   Required password of at least 10 characters for the ``temp-admin`` account.
   It is used only when the database is first created.

.. data:: keycloak_admin_allowed_addresses

   List of IP addresses and networks that may access the admin console and the
   ``master`` realm, default ``[]``, which allows only the server itself.

Backups
=======

Back up the Keycloak database and the vaulted inventory secrets.

Verification
============

From the repository root, run the local validation tests::

  ANSIBLE_LOCAL_TEMP=/tmp/ansible python -m unittest discover -s ansible-collections/grnet/auth/roles/keycloak/tests

After deployment, run ``roles/keycloak/tests/smoke.yml`` with the normal
inventory variables, from a machine other than the server, to check Keycloak
and the website.
