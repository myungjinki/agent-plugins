"""플러그인마다 Claude와 Codex 매니페스트의 이름과 버전이 같은지 확인한다."""

import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PluginManifestTests(unittest.TestCase):
    def test_name_and_version_match_between_manifests(self):
        directories = [path for path in sorted((ROOT / "plugins").iterdir()) if path.is_dir()]
        with ThreadPoolExecutor() as executor:
            manifests = {
                (directory.name, tool): executor.submit(
                    (directory / f".{tool}-plugin/plugin.json").read_text, encoding="utf-8"
                )
                for directory in directories
                for tool in ("claude", "codex")
            }

        for directory in directories:
            plugin = directory.name
            with self.subTest(plugin=plugin):
                claude = json.loads(manifests[plugin, "claude"].result())
                codex = json.loads(manifests[plugin, "codex"].result())
                for field in ("name", "version"):
                    with self.subTest(field=field):
                        self.assertEqual(claude[field], codex[field])


if __name__ == "__main__":
    unittest.main()
