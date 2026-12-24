from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("farman_pipeline.py")
SPEC = importlib.util.spec_from_file_location("farman_pipeline", MODULE_PATH)
assert SPEC and SPEC.loader
fp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fp)


class ConfidentialityScanTests(unittest.TestCase):
    def test_detects_internal_host_path_ip_and_sid(self):
        text = "LAB-GitLab /etc/rmmzit/server.env 192.168.10.20 77.104.84.6 S-1-5-21-1-2-3-1001"
        result = fp.scan_f12_markers(text)
        self.assertEqual(result["total_occurrences"], 5)
        self.assertEqual(
            {item["marker"] for item in result["findings"]},
            {"INTERNAL_HOSTNAME", "INTERNAL_PATH", "INTERNAL_IP", "INTERNAL_SID"},
        )

    def test_finding_does_not_disclose_matched_value(self):
        result = fp.scan_f12_markers("LAB-RMMZit")
        self.assertNotIn("LAB-RMMZit", str(result))
        self.assertEqual(result["findings"][0]["marker"], "INTERNAL_HOSTNAME")

    def test_redacted_public_labels_pass(self):
        result = fp.scan_f12_markers("Build Host; Farman Server; INTERNAL_LAB_ARCHIVE; 127.0.0.1; 8.8.8.8")
        self.assertEqual(result["total_occurrences"], 0)

    def test_public_surface_includes_docs_and_workflows(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "README.md").write_text("Build Host", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "guide.md").write_text("LAB-GitLab", encoding="utf-8")
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "ci.yml").write_text("192.168.1.5", encoding="utf-8")
            (root / "docs" / "FARMAN-PIPELINE-AUDIT.md").write_text("LAB-RMMZit", encoding="utf-8")
            text = fp.scan_public_surface(root)
            result = fp.scan_f12_markers(text)
            self.assertEqual(result["total_occurrences"], 2)


if __name__ == "__main__":
    unittest.main()
