import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jellyfin_music_replay.config import load_config


class ConfigLoadingTests(unittest.TestCase):
    def test_missing_specified_config_is_created_and_does_not_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            specified_config = root / "missing" / "specified.env"
            (root / "config.env").write_text(
                "JELLYFIN_URL=http://fallback\n"
                "JELLYFIN_USERNAME=fallback\n"
                "JELLYFIN_PASSWORD=fallback\n"
                "PLAYBACK_REPORTING_DB=/fallback.db\n",
                encoding="utf-8",
            )

            with (
                patch.dict(os.environ, {}, clear=True),
                patch("jellyfin_music_replay.config.Path.cwd", return_value=root),
                self.assertRaises(SystemExit),
                patch("builtins.print") as printed,
            ):
                load_config(config_path=specified_config)

            self.assertTrue(specified_config.exists())
            self.assertIn("JELLYFIN_URL=", specified_config.read_text(encoding="utf-8"))
            message = " ".join(str(call) for call in printed.call_args_list)
            self.assertIn(str(specified_config), message)

    def test_missing_required_values_prompt_existing_config_without_creating_user_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_file = root / "specified.env"
            config_file.write_text("JELLYFIN_URL=http://localhost:8096\n", encoding="utf-8")
            user_config = root / "user-config"

            with (
                patch.dict(os.environ, {}, clear=True),
                patch("jellyfin_music_replay.config.user_config_path", return_value=user_config),
                self.assertRaises(SystemExit),
                patch("builtins.print") as printed,
            ):
                load_config(config_path=config_file)

            message = " ".join(str(call) for call in printed.call_args_list)
            self.assertIn(str(config_file), message)
            self.assertFalse((user_config / "config.env").exists())

    def test_missing_required_values_create_user_template_only_when_no_file_is_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            user_config = root / "user-config"

            with (
                patch.dict(os.environ, {}, clear=True),
                patch("jellyfin_music_replay.config.user_config_path", return_value=user_config),
                patch("jellyfin_music_replay.config.Path.cwd", return_value=root),
                self.assertRaises(SystemExit),
            ):
                load_config()

            destination = user_config / "config.env"
            self.assertTrue(destination.exists())
            self.assertIn("JELLYFIN_URL=", destination.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
