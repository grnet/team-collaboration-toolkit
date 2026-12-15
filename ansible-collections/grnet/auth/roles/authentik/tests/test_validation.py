"""Check the guard against missing or weak Authentik settings."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

VALID = {
    'authentik_version': '2026.11.0',
    'authentik_fqdn': 'auth.example.org',
    'authentik_database_password': 'test',
    'authentik_secret_key': 'x' * 50,
    'authentik_admin_password': 'y' * 10,
}


class ValidationTests(unittest.TestCase):
    def test_settings(self):
        role = Path(__file__).resolve().parents[1]
        for overrides, success in [
            ({}, True),
            ({'authentik_version': '2026.11'}, False),
            ({'authentik_fqdn': 'localhost'}, False),
            ({'authentik_database_name': 'ak?x'}, False),
            ({'authentik_database_user': 'ak/x'}, False),
            ({'authentik_database_password': ''}, False),
            ({'authentik_database_password': 'x' * 100}, False),
            ({'authentik_secret_key': 'x' * 49}, False),
            ({'authentik_admin_password': 'y' * 9}, False),
            ({'authentik_environment': {'AUTHENTIK_EMAIL__PORT': 587}}, False),
            ({'authentik_database_password': '12e45'}, False),
            ({'authentik_secret_key': '1' * 50}, False),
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
