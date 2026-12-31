import glob
import importlib.util
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("providerv3.py")
SPEC = importlib.util.spec_from_file_location("providerv3_under_test", SCRIPT)
manager = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(manager)


class ProviderManagerTests(unittest.TestCase):
    def test_default_duplicate_action_adds_100_separate_keys(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(
            os.environ, {"XDG_CONFIG_HOME": temp}
        ):
            config_path = manager.global_config_path()
            answers = []
            for number in range(1, 101):
                answers.extend(["", ""])  # default base URL and provider name
                if number > 1:
                    answers.append("")  # Enter must choose a separate account
                answers.extend([f"test-key-{number}", "test-model"])
            reply = iter(answers)

            with patch.object(manager, "ask", side_effect=lambda *a, **k: next(reply)), patch.object(
                manager, "say"
            ), patch.object(manager, "reload_and_check", return_value=True):
                for _ in range(100):
                    manager.add_provider("openrouter")

            config = manager.load_config()[1]
            providers = config["providers"]
            self.assertEqual(len(providers), 100)
            self.assertEqual(len({p["settings"]["apiKey"] for p in providers.values()}), 100)
            self.assertIn("openrouter", providers)
            self.assertIn("openrouter-100", providers)
            self.assertEqual(stat.S_IMODE(os.stat(config_path).st_mode), 0o600)
            backups = glob.glob(config_path + ".bak-*")
            self.assertTrue(backups)
            self.assertTrue(all(stat.S_IMODE(os.stat(path).st_mode) == 0o600 for path in backups))

    def test_existing_config_and_backup_are_private_after_save(self):
        with tempfile.TemporaryDirectory() as temp:
            config_path = Path(temp) / "provider.json"
            config_path.write_text('{"old": true}\n', encoding="utf-8")
            os.chmod(config_path, 0o644)
            with patch.object(manager, "say"):
                manager.save_config(str(config_path), {"secret": "test-key"})
            self.assertEqual(stat.S_IMODE(config_path.stat().st_mode), 0o600)
            backups = list(config_path.parent.glob("provider.json.bak-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(stat.S_IMODE(backups[0].stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
