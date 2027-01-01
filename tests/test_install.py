import importlib.util
from pathlib import Path
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('installer', ROOT / 'install.py')
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def test_preservation_backup_and_idempotence(self):
        original = 'model="previous"\n[agents] # comment\nenabled=false\n[features]\njs_repl=false\n'
        with tempfile.TemporaryDirectory() as td:
            target = Path(td)
            (target / 'config.toml').write_text(original)
            (target / 'AGENTS.md').write_text('Keep personal instruction.\n')
            (target / 'AGENTS.override.md').write_text('Keep override.\n')
            result = installer.install(target)
            config = tomllib.loads((target / 'config.toml').read_text())
            self.assertFalse(config['features']['js_repl'])
            self.assertTrue(config['agents']['enabled'])
            self.assertTrue((target / 'AGENTS.md').read_text().startswith('Keep personal instruction.'))
            self.assertTrue((target / 'AGENTS.override.md').read_text().startswith('Keep override.'))
            self.assertEqual((Path(result['backup']) / 'config.toml').read_text(), original)
            self.assertEqual(installer.install(target)['changed'], [])

    def test_owner_worker_and_speed_are_separate(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td)
            original = 'model="gpt-6.2-sol"\nservice_tier="priority"\n[other]\nservice_tier="keep"\n'
            config = target / 'config.toml'
            config.write_text(original)
            installer.install(target, policy_only=True)
            self.assertEqual(config.read_text(), original)
            installer.install(target)
            settings = tomllib.loads(config.read_text())
            self.assertEqual(settings['model'], 'gpt-6.3-astra')
            self.assertEqual(settings['model_reasoning_effort'], 'medium')
            self.assertNotIn('service_tier', settings)
            self.assertEqual(settings['other']['service_tier'], 'keep')
            self.assertEqual(settings['agents']['default_subagent_model'], 'gpt-6.2-sol')
            self.assertEqual(settings['agents']['default_subagent_reasoning_effort'], 'medium')
            roles = sorted((target / 'agents').glob('reliability_*.toml'))
            self.assertEqual(len(roles), 9)
            for role in roles:
                parsed = tomllib.loads(role.read_text())
                expected = {
                    'reliability_light_worker': ('gpt-6-luna', 'low'),
                    'reliability_visual_worker': ('gpt-6.1-terra', 'low'),
                    'reliability_worker': ('gpt-6.2-sol', 'medium'),
                }.get(role.stem, ('gpt-6.3-astra', 'medium'))
                self.assertEqual((parsed['model'], parsed['model_reasoning_effort']), expected)
            self.assertEqual(installer.install(target)['changed'], [])

    def test_policy_only_preserves_settings_roles_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td)
            original_config = 'model="chosen-by-owner"\n[agents]\nenabled=false\n'
            (target / 'config.toml').write_text(original_config)
            (target / 'agents').mkdir()
            role = target / 'agents/reliability_worker.toml'
            role.write_text('name="custom-role"\n')
            (target / 'AGENTS.md').write_text('Keep unrelated instructions.\n')
            (target / 'AGENTS.override.md').write_text('Keep override.\n')
            result = installer.install(target, policy_only=True)
            self.assertEqual((target / 'config.toml').read_text(), original_config)
            self.assertEqual(role.read_text(), 'name="custom-role"\n')
            self.assertTrue((target / 'AGENTS.md').read_text().startswith('Keep unrelated instructions.'))
            self.assertTrue((target / 'AGENTS.override.md').read_text().startswith('Keep override.'))
            self.assertIn('Reliability workflow v2', (target / 'AGENTS.md').read_text())
            self.assertIn('L0/L1/L2', (target / 'reliability/WORKFLOW.md').read_text())
            self.assertNotIn('config.toml', result['files'])
            self.assertEqual(installer.install(target, policy_only=True)['changed'], [])

    def test_multiline_ambiguity_fails_before_writes(self):
        original = 'developer_instructions = """\nmodel_reasoning_effort = "literal content"\n"""\n'
        with tempfile.TemporaryDirectory() as td:
            target = Path(td)
            (target / 'config.toml').write_text(original)
            with self.assertRaisesRegex(ValueError, 'semantic preservation'):
                installer.install(target)
            self.assertEqual((target / 'config.toml').read_text(), original)
            self.assertEqual(sorted(p.name for p in target.iterdir()), ['config.toml'])

    def test_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / 'new-home'
            self.assertTrue(installer.install(target, dry_run=True)['changed'])
            self.assertFalse(target.exists())

    def test_write_failure_rolls_back(self):
        with tempfile.TemporaryDirectory() as td:
            target = Path(td)
            (target / 'config.toml').write_text('model="previous"\n')
            write = installer.atomic_write
            failed = False

            def fail_once(path, content, mode=0o600):
                nonlocal failed
                if path.name == 'config.toml' and not failed:
                    failed = True
                    raise OSError('Injected failure')
                return write(path, content, mode)

            with patch.object(installer, 'atomic_write', side_effect=fail_once):
                with self.assertRaises(OSError):
                    installer.install(target)
            self.assertFalse((target / 'AGENTS.md').exists())
            self.assertEqual((target / 'config.toml').read_text(), 'model="previous"\n')


if __name__ == '__main__':
    unittest.main()
