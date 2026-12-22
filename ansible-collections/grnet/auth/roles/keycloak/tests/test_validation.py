"""Check the guard against missing or weak Keycloak settings."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

VALID = {
    'keycloak_version': '26.8.4',
    'keycloak_fqdn': 'auth.example.org',
    'keycloak_database_password': 'test',
    'keycloak_admin_password': 'y' * 10,
}


class ValidationTests(unittest.TestCase):
    def test_settings(self):
        role = Path(__file__).resolve().parents[1]
        for overrides, success in [
            ({}, True),
            ({'keycloak_admin_allowed_addresses': ['192.0.2.1', '2001:db8::/32']}, True),
            ({'keycloak_version': '26.10.0'}, True),
            ({'keycloak_version': '26.8'}, False),
            ({'keycloak_version': '26.8.3'}, False),
            ({'keycloak_fqdn': 'localhost'}, False),
            ({'keycloak_database_name': 'kc?x'}, False),
            ({'keycloak_database_user': 'kc/x'}, False),
            ({'keycloak_database_password': ''}, False),
            ({'keycloak_admin_password': 'y' * 9}, False),
            ({'keycloak_admin_password': 'y' * 10 + '\t'}, False),
            ({'keycloak_database_password': 'test\n'}, False),
            ({'keycloak_database_password': 'x01 $\\"'}, True),
            ({'keycloak_admin_allowed_addresses': '192.0.2.1'}, False),
            ({'keycloak_admin_allowed_addresses': ['all']}, False),
            ({'keycloak_admin_allowed_addresses': ['192.0.2.300']}, False),
            ({'keycloak_admin_allowed_addresses': ['192.0.2.0/33']}, False),
            ({'keycloak_admin_allowed_addresses': ['2001:db8:::1']}, False),
            ({'keycloak_admin_allowed_addresses': ['192.0.2.1; allow all']}, False),
        ]:
            with self.subTest(overrides=overrides), tempfile.TemporaryDirectory() as tmp:
                settings = yaml.safe_load((role / 'defaults/main.yml').read_text())
                settings.update(VALID, **overrides)
                playbook = Path(tmp) / 'validate.yml'
                playbook.write_text(yaml.safe_dump([{
                    'hosts': 'localhost', 'gather_facts': False, 'vars': settings,
                    'tasks': [{'ansible.builtin.import_tasks': str(role / 'tasks/validate.yml')}],
                }]))
                result = subprocess.run(
                    ['ansible-playbook', '-i', 'localhost,', '-c', 'local', str(playbook)],
                    env={**os.environ, 'ANSIBLE_LOCAL_TEMP': tmp}, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
