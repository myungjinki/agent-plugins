"""두 마켓플레이스가 실제 플러그인 폴더를 모두 등록했는지 확인한다."""

import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MarketplaceTests(unittest.TestCase):
    def test_both_marketplaces_register_each_plugin_directory_once(self):
        expected = [
            directory.relative_to(ROOT)
            for directory in (ROOT / "plugins").iterdir()
            if directory.is_dir()
        ]

        claude_path = ROOT / ".claude-plugin/marketplace.json"
        codex_path = ROOT / ".agents/plugins/marketplace.json"
        with ThreadPoolExecutor(max_workers=2) as executor:
            claude = executor.submit(claude_path.read_text, encoding="utf-8")
            codex = executor.submit(codex_path.read_text, encoding="utf-8")

        with self.subTest(marketplace=claude_path.name, tool="Claude"):
            plugins = json.loads(claude.result())["plugins"]
            actual = [Path(plugin["source"]) for plugin in plugins]
            self.assertCountEqual(actual, expected)

        with self.subTest(marketplace=codex_path.name, tool="Codex"):
            plugins = json.loads(codex.result())["plugins"]
            actual = [Path(plugin["source"]["path"]) for plugin in plugins]
            self.assertCountEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
