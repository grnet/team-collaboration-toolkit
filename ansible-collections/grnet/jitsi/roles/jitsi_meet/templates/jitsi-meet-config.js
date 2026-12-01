var config = {
    hosts: {
        domain: 'meet.jitsi',
        anonymousdomain: 'guest.meet.jitsi',
        muc: 'muc.meet.jitsi',
    },

    bosh: '/http-bind',

    testing: {
    },

    flags: {
    },

    enableNoAudioDetection: true,
    enableNoisyMicDetection: true,
    channelLastN: {{ jitsi_meet_channel_last_n }},
    enableWelcomePage: true,

    p2p: {
        enabled: true,
        stunServers: [
            {% if coturn_fqdn | default('') != '' %}
            { urls: 'stun:{{ coturn_fqdn }}:3478' },
            {% else %}
            { urls: 'stun:meet-jit-si-turnrelay.jitsi.net:443' },
            {% endif %}
        ],
    },

    analytics: {
    },

    mouseMoveCallbackInterval: 1000,

    hiddenDomain: 'recorder.meet.jitsi',

    localRecording: {
      {{ jitsi_local_recording_config }}
    },

    recordingService: {
        enabled: true,
        sharingEnabled: false,
    },

    liveStreaming: {
        enabled: false,
    },

    {#
      Note on collabServerBaseUrl: Through experimentation I've found
      that the "https" is ignored and replaced with "wss"; however, it
      must be there, and it must be "https", not "http". In addition,
      any path after the hostname is also ignored; the request is always
      "wss://hostname/socket.io/(.*)". So the only thing jitsi-meet
      appears to be doing is extracting the hostname from the
      collabServerBaseUrl.
    #}
    whiteboard: {
      enabled: true,
      collabServerBaseUrl: 'https://{{ jitsi_fqdn }}/',
    },
{% if jitsi_meet_config_extra %}

    // Site-specific settings (jitsi_meet_config_extra). In a JavaScript
    // object literal the last definition of a property wins, so these
    // replace any setting above with the same name (whole values, e.g.
    // a whole p2p: { ... } object; there is no merging).
    {{ jitsi_meet_config_extra | trim | indent(4) }}
{% endif %}
};
