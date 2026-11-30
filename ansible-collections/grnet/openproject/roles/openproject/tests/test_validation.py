"""Check the guard against missing or weak OpenProject settings."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

VALID = {
    'openproject_version': '17.9.8',
    'openproject_fqdn': 'openproject.example.org',
    'openproject_database_password': 'test',
    'openproject_secret_key_base': 'x' * 64,
    'openproject_admin_password': 'y' * 10,
}


class ValidationTests(unittest.TestCase):
    def test_settings(self):
        role = Path(__file__).resolve().parents[1]
        for overrides, success in [
            ({}, True),
            ({'openproject_version': '17'}, False),
            ({'openproject_version': 'latest'}, False),
            ({'openproject_fqdn': 'localhost'}, False),
            ({'openproject_database_password': ''}, False),
            ({'openproject_database_name': 'op?x'}, False),
            ({'openproject_database_user': 'op/x'}, False),
            ({'openproject_secret_key_base': 'x' * 63}, False),
            ({'openproject_admin_password': 'admin'}, False),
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
