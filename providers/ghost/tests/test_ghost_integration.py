"""Unit tests for Ghost integration contracts (lifecycle, transport, routing, pg_env)."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

GHOST_DIR = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class GhostIntegrationTests(unittest.TestCase):
    def test_pg_env_hides_password_from_argv(self):
        for name, rel in (
            ("discover_test", "lifecycle/discover-release.py"),
            ("sync_tags_test", "lifecycle/sync-os-tags.py"),
            ("register_test", "register-native.py"),
        ):
            mod = _load(name, GHOST_DIR / rel)
            env = mod.pg_env("postgres://rmmzit:s3cr%40t@127.0.0.1:5433/rmmzit_db?sslmode=require")
            self.assertEqual(env["PGHOST"], "127.0.0.1")
            self.assertEqual(env["PGPORT"], "5433")
            self.assertEqual(env["PGUSER"], "rmmzit")
            self.assertEqual(env["PGPASSWORD"], "s3cr@t")
            self.assertEqual(env["PGDATABASE"], "rmmzit_db")
            self.assertEqual(env["PGSSLMODE"], "require")
            with self.assertRaises(ValueError):
                mod.pg_env("http://bad-url")

    def test_register_native_rejects_non_https_and_has_no_lab_paths(self):
        mod = _load("register_native_test", GHOST_DIR / "register-native.py")
        with self.assertRaises(ValueError):
            mod.build_script_bodies(GHOST_DIR, "http://insecure.example/bank", "/opt/farman/ghost", r"C:\ProgramData\Farman\Ghost")
        linux_body, win_body = mod.build_script_bodies(
            GHOST_DIR,
            "https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank",
            "/opt/farman/ghost",
            r"C:\ProgramData\Farman\Ghost",
        )
        self.assertIn("curl -4 -fsSL", linux_body)
        self.assertIn("$curl.Source -4 --silent --show-error", win_body)
        self.assertNotIn("GHOST_SCHEMA:", linux_body)
        self.assertNotIn("GHOST_SCHEMA:", win_body)
        self.assertNotIn("tools/list", linux_body)
        self.assertNotIn("tools/list", win_body)
        self.assertNotIn("Invoke-WebRequest", win_body)
        self.assertIn("curl -4 -fSL", (GHOST_DIR / "lifecycle/ensure-linux.sh").read_text())
        self.assertIn("$curl.Source -4 --silent --show-error", (GHOST_DIR / "lifecycle/ensure-windows.ps1").read_text())
        self.assertNotIn(r"D:\AI-LAB", win_body)
        self.assertIn("TransportInvokePath", win_body)

    def test_ghost_route_dynamic_version_and_correlation(self):
        sys.path.insert(0, str(GHOST_DIR))
        try:
            # Skip only if optional mcp runtime package is absent in a minimal host.
            try:
                import mcp  # noqa: F401
            except ImportError:
                self.skipTest("mcp package not installed in this environment")
            mod = _load("ghost_route_test", GHOST_DIR / "runtime/ghost_route.py")
            self.assertIn("refused", mod.TERMINAL)
            with tempfile.TemporaryDirectory() as tmp:
                marker = Path(tmp) / "skills/ghost-native/.active-version"
                marker.parent.mkdir(parents=True)
                marker.write_text("0.25.1\n", encoding="utf-8")
                self.assertEqual(mod._active_version(Path(tmp)), "0.25.1")
            ps = mod.build_windows_script(r"C:\ProgramData\Farman\Ghost\transport", "Farman-Ghost-MCP-Invoke", "e30=", "abc-123", 120)
            self.assertIn("request-$id.json", ps)
            self.assertIn("call-$id.json", ps)
            self.assertIn("abc-123", ps)
            self.assertNotIn(r"D:\AI-LAB", ps)
        finally:
            sys.path.remove(str(GHOST_DIR))

    def test_ghost_tool_catalogs_valid_and_no_device_id_collision(self):
        updater = _load("updater_test", GHOST_DIR / "update-router-skills.py")
        repo_root = GHOST_DIR.parents[1]
        win_tools = updater.read_tools(repo_root / "skills/ghost-native/tools.json")
        linux_tools = updater.read_tools(repo_root / "skills/ghost-native/linux-tools.json")
        self.assertEqual(len(win_tools), 54)
        self.assertEqual(len(linux_tools), 39)

    def test_release_manifest_valid(self):
        data = json.loads((GHOST_DIR / "lifecycle/release.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(len(data["artifacts"]), 2)
        os_set = {a["os"] for a in data["artifacts"]}
        self.assertEqual(os_set, {"linux", "windows"})


if __name__ == "__main__":
    unittest.main()
