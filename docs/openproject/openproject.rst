===========
openproject
===========

``grnet.openproject.openproject`` runs an explicitly selected release of the
official all-in-one OpenProject Docker image. OpenProject's Debian packages
are not built for Debian 13, so upstream recommends Docker for new
installations. The role installs Docker, but uses the host's PostgreSQL
rather than the database inside the image, so the database is backed up with
the server's other databases. Run ``aptiko.general.postgresql`` and
``aptiko.general.webserver`` first.

The container is called ``openproject`` and listens on ``127.0.0.1:8091``
behind Apache or nginx. It connects to PostgreSQL through the Unix socket in
``/var/run/postgresql``. Attachments are stored in
``/var/lib/openproject/assets``. The container runs the database migrations
when it starts. Logs are available with ``docker logs openproject``.

Example
=======

Define ``postgres_password``, ``openproject_database_password``,
``openproject_secret_key_base`` and ``openproject_admin_password`` in vaulted
inventory variables. Generate the secret key base with
``openssl rand -hex 64``. For example::

  - hosts: openproject
    become: true
    vars:
      openproject_version: "17.9.8"
      openproject_fqdn: openproject.example.org
      webserver_type: nginx
      website_letsencrypt_admin: admin@example.org
    roles:
      - aptiko.general.postgresql
      - aptiko.general.webserver
      - grnet.openproject.openproject

DNS for the hostname must point to this server. Ports 80 and 443 must be
reachable for Let's Encrypt.

After the first installation, log in as ``admin`` with
``openproject_admin_password``. Then, in Administration, set the
administrator's email address, configure email delivery and, if needed,
LDAP authentication.

The container is on Docker's default bridge network, so ``localhost`` inside
it is the container, not the host: point SMTP to an external relay. If
``base_setup_firewall`` is set, ``aptiko.general.base`` drops all forwarded
traffic, so the container cannot open any outgoing connection, for example
to an SMTP relay or an LDAP server. Users can still use OpenProject, but
email and LDAP will not work until the firewall allows forwarding from
``docker0``, which the base role currently provides no way to do.

Parameters
==========

.. data:: openproject_version

   Required quoted tag of the ``openproject/openproject`` image, for example
   ``"17.9.8"``. No default or automatic upgrades. Changing it recreates the
   container with that release, which migrates the database when it starts.
   Back up before upgrading: downgrading does not reverse database
   migrations. Upgrade one major version at a time, as described in the
   upstream release notes.

.. data:: openproject_fqdn

   Required hostname.

.. data:: openproject_ssl

   Website SSL setting, default ``letsencrypt``. ``off`` uses HTTP and is
   intended only for local testing.

.. data:: openproject_database_name
          openproject_database_user
          openproject_database_password

   Database and user default to ``openproject`` and may contain only
   lowercase letters, digits and underscores; the password is required.

.. data:: openproject_secret_key_base

   Required random secret of at least 64 characters, used to sign cookies
   and encrypt data in the database. Keep it in Ansible Vault and never
   change it: encrypted data would become unreadable.

.. data:: openproject_admin_password

   Required password of at least 10 characters for the ``admin`` account.
   It is used only when the database is first created; afterwards, change
   it in OpenProject.

.. data:: openproject_default_language

   Default ``en``. The language of the initial data created on first
   installation, and the default language of new users.

Backups
=======

Back up the OpenProject database, ``/var/lib/openproject/assets`` and the
vaulted inventory secrets together.
