.. _jitsi_reference:

=======================
Jitsi modules reference
=======================

Variables and options
=====================

- ``jitsi_fqdn``: The domain where jitsi meet is listening.
- ``jitsi_release_number``: The Jitsi release to install. This is shared
  by the Jitsi Meet and Jitsi Videobridge roles and must be specified in
  the inventory. The ``jitsi_meet`` role downloads the matching prebuilt
  ``jitsi-meet-web`` and ``jitsi-meet-prosody`` packages from
  https://download.jitsi.org/stable/, finding their version in the
  dependencies of that release's ``jitsi-meet`` package.
- ``jitsi_meet_group``: The inventory group containing the Jitsi Meet
  server for this installation. Used by the ``jitsi_jvb`` role and must
  be specified in the inventory.
- ``jitsi_jvb_group``: The inventory group containing the videobridges
  for this installation; the default is ``jitsi_jvb``. Used by the
  ``jitsi_meet`` role.
- ``jitsi_jibri_group``: The inventory group containing Jibri servers
  for this installation; the default is ``jibri``. Used by the
  ``jitsi_meet`` role.
- ``jitsi_jibri_fqdn``: The domain name of the jibri server (used for
  downloading recordings).
- ``jitsi_check_min_operational_bridges``: The number of operational
  videobridges Jicofo must see for the ``jitsi_check`` role to succeed;
  the default is 1. See :ref:`jitsi_playbook`.
- ``jitsi_local_recording_config``: A JS snippet with the Jitsi Meet
  configuration for ``localRecording``. The default is ``disable: true``.
  See :ref:`jitsi_recording` for more information.
- ``jitsi_meet_config_extra``: A JS snippet with more Jitsi Meet
  configuration properties, added at the end of ``config`` in
  ``config.js``. The default is empty. For example::

      jitsi_meet_config_extra: |
        channelLastN: 20,
        prejoinConfig: { enabled: true },

  A property given here replaces the one the role sets, if any, as a
  whole (objects are not merged). The snippet is served to every
  browser, so don't put secrets in it. The playbook fails without
  changing ``config.js`` if the result doesn't run, e.g. because of a
  syntax error or an unquoted string.
- ``jitsi_jicofo_password``: Jicofo logs in to prosody as user "focus"
  with this password.
- ``jitsi_jvb_user``, ``jitsi_jvb_password``: Username and password
  for the videobridge. The user is registered in prosody, and
  subsequently the videobridges connect to
  prosody as this user. The user is also apparently used for SIP, but
  this is currently not supported by this role.
- ``jitsi_jibri_password``, ``jitsi_recorder_password``: The passwords
  of the prosody ``jibri`` and ``recorder`` users, which are used by
  Jibri (see :ref:`jitsi_recording`).
- ``jitsi_ldap_*``: See :ref:`ldap`.
- ``coturn_fqdn``: The FQDN of the coturn server. When specified, the
  ``jitsi_meet`` role advertises that server to clients over Prosody.
- ``jitsi_turn_secret``: The secret shared by Prosody and coturn. Pass
  the same value to the coturn role as ``coturn_static_auth_secret``.
- ``jitsi_prometheus_exporter_port``: The port on which the prometheus
  exporter is listening; the default is 9102. See
  :ref:`jitsi_statistics`.
- ``jitsi_excalidraw_backend_port``: The port on which the excalidraw
  backend is listening; the default is 1080. See
  :ref:`jitsi_whiteboard`.
- ``jitsi_excalidraw_backend_prometheus_port``: The port on which
  excalidraw is providing data for prometheus; the default is 9091. See
  :ref:`jitsi_whiteboard`.
- ``jitsi_welcome_background_image``: The filename of the background
  image that will be used on the Jitsi Meet front page, on top. If
  unspecified, Jitsi's default image will be used. If specified, a file
  with that name must exist in the ``files`` subdirectory of the
  playbook (or `any directory where Ansible will search`_). The file
  must be a ``.png`` with a resolution of 1280x437.
- ``jitsi_favicon``: The filename of the favicon. If unspecified,
  Jitsi's default favicon will be used. If specified, a file
  with that name must exist in the ``files`` subdirectory of the
  playbook (or `any directory where Ansible will search`_). If
  specified, it should not have the value "favicon.svg"; this is Jitsi's
  default value and in this case the playbook will consider that the
  default Jitsi favicon will be used.
- ``jitsi_html_title``: The HTML title for Jitsi Meet. If unspecified,
  Jitsi's default HTML title will be used.
- ``jitsi_welcome_header_title``: A hash with the welcome header title
  in various languages; for example::

     jitsi_welcome_header_title:
       en: My own Jitsi installation
       el: Η δική μου εγκατάσταση Jitsi

  If unspecified, the default welcome header title is used. If
  specified, the welcome header is only modified in the specified
  languages, and the default welcome header title will be used in the
  unspecified languages.
- ``jitsi_welcome_header_subtitle``: Like
  ``jitsi_welcome_header_title``, but for the subtitle.
- ``jitsi_meet_meta_title``, ``jitsi_meet_meta_description``: The title
  and description used in OpenGraph and similar meta HTML attributes.
  Third-party services such as Matrix, Slack, X etc. may display these
  when a link to the Jitsi Meet server is posted. The defaults are
  "Jitsi Meet" for the title and "Join a WebRTC video conference powered
  by the Jitsi Videobridge" for the description (these are actually the
  stock defaults).

.. _any directory where Ansible will search: https://docs.ansible.com/ansible/latest/playbook_guide/playbook_pathing.html#resolving-local-relative-paths
