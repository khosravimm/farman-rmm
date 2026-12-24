"""Unit tests for canonical Farman MCP sequence, recovery, adapter, and config."""
import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import MagicMock

MCP_DIR = Path(__file__).resolve().parents[1]
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

import farman_sequence as seq
import farman_task_reconcile as rec
import farman_recovery_migration as mig
from rmmzit_adapter import RMMZit


class SequencePerLaneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "state.db"
        seq.init(self._connect)

    def tearDown(self):
        self.tmp.cleanup()

    def _connect(self):
        c = sqlite3.connect(str(self.db_path), timeout=5)
        c.row_factory = sqlite3.Row
        return c

    def test_offline_device_does_not_block_healthy_device(self):
        # Device 1 gets a retryable error (e.g., transient/offline network error)
        j1 = seq.enqueue(self._connect, 1, "powershell", "echo 1", 60, "key-dev1")
        j2 = seq.enqueue(self._connect, 2, "bash", "echo 2", 60, "key-dev2")
        self.assertNotEqual(j1["lane"], j2["lane"])

        api = MagicMock()
        def fake_submit(dev, shell, script, timeout, key, **kwargs):
            if dev == 1:
                return {"error": True, "http_status": 503, "retryable": True, "detail": "offline"}
            return {"id": 200}
        api.submit_script.side_effect = fake_submit
        api.task_status.return_value = {"id": 200, "status": "done"}

        # First step hits device 1 -> retryable backoff, stays submitting
        self.assertTrue(seq.step(self._connect, lambda: api))
        self.assertEqual(seq.status(self._connect, j1["id"])["state"], "submitting")

        # Next step MUST advance device 2 instead of blocking behind device 1!
        self.assertTrue(seq.step(self._connect, lambda: api))
        self.assertEqual(seq.status(self._connect, j2["id"])["state"], "running")
        self.assertEqual(seq.status(self._connect, j2["id"])["native_id"], 200)

        # Next eligible step polls device 2 to completion
        with closing(self._connect()) as c, c:
            c.execute("UPDATE sequence_jobs SET next_attempt_at=0 WHERE id=?", (j2["id"],))
        self.assertTrue(seq.step(self._connect, lambda: api))
        self.assertEqual(seq.status(self._connect, j2["id"])["state"], "done")

    def test_legacy_queued_payload_defaults_to_system(self):
        legacy = seq.enqueue(self._connect, 7, "bash", "echo legacy", 60, "legacy-system")
        with closing(self._connect()) as c, c:
            c.execute(
                "UPDATE sequence_jobs SET payload=? WHERE id=?",
                (json.dumps([7, "bash", "echo legacy", 60]), legacy["id"]),
            )
        api = MagicMock()
        api.submit_script.return_value = {"id": 707}
        seq.step(self._connect, lambda: api)
        api.submit_script.assert_called_once_with(
            7, "bash", "echo legacy", 60, "legacy-system", run_as=None, user=None,
        )
        self.assertEqual(seq.status(self._connect, legacy["id"])["state"], "running")

    def test_user_context_is_persisted_and_submitted_natively(self):
        job = seq.enqueue(
            self._connect, 2, "powershell", "whoami", 60, "user-context-key",
            execution_context="user", target_user=r"SAFE-LAPTOP\mahdi",
        )
        api = MagicMock()
        api.submit_script.return_value = {"id": 808}
        seq.step(self._connect, lambda: api)
        api.submit_script.assert_called_once_with(
            2, "powershell", "whoami", 60, "user-context-key",
            run_as="user", user=r"SAFE-LAPTOP\mahdi",
        )
        self.assertEqual(seq.status(self._connect, job["id"])["state"], "running")

    def test_same_lane_preserves_strict_order(self):
        j1 = seq.enqueue(self._connect, 1, "bash", "step1", 60, "k1", lane="mission-alpha")
        j2 = seq.enqueue(self._connect, 2, "bash", "step2", 60, "k2", lane="mission-alpha")

        submitted = []
        api = MagicMock()
        def fake_submit(dev, shell, script, timeout, key, **kwargs):
            submitted.append(script)
            return {"id": 100 + len(submitted)}
        api.submit_script.side_effect = fake_submit
        api.task_status.return_value = {"id": 101, "status": "running"}

        seq.step(self._connect, lambda: api)
        self.assertEqual(submitted, ["step1"])

        # While step1 is running, step2 MUST NOT be submitted.
        with closing(self._connect()) as c, c:
            c.execute("UPDATE sequence_jobs SET next_attempt_at=0 WHERE id=?", (j1["id"],))
        seq.step(self._connect, lambda: api)
        self.assertEqual(submitted, ["step1"])

        # Once step1 reaches terminal 'refused' (native approval rejection), step2 may proceed.
        api.task_status.return_value = {"id": 101, "status": "refused"}
        with closing(self._connect()) as c, c:
            c.execute("UPDATE sequence_jobs SET next_attempt_at=0 WHERE id=?", (j1["id"],))
        seq.step(self._connect, lambda: api)
        self.assertEqual(seq.status(self._connect, j1["id"])["state"], "refused")

        seq.step(self._connect, lambda: api)
        self.assertEqual(submitted, ["step1", "step2"])

    def test_depends_on_fails_child_when_parent_fails(self):
        p = seq.enqueue(self._connect, 1, "bash", "parent", 60, "kp")
        child = seq.enqueue(self._connect, 2, "bash", "child", 60, "kc", depends_on=p["id"])

        api = MagicMock()
        api.submit_script.return_value = {"error": True, "http_status": 400, "detail": "bad request"}
        seq.step(self._connect, lambda: api)
        self.assertEqual(seq.status(self._connect, p["id"])["state"], "failed")

        seq.step(self._connect, lambda: api)
        c_row = seq.status(self._connect, child["id"])
        self.assertEqual(c_row["state"], "failed")
        self.assertIn("dependency", c_row["error"])

    def test_idempotency_conflict_rejected(self):
        j1 = seq.enqueue(self._connect, 1, "bash", "echo a", 60, "dup-key")
        j_same = seq.enqueue(self._connect, 1, "bash", "echo a", 60, "dup-key")
        self.assertEqual(j1["id"], j_same["id"])
        j_diff = seq.enqueue(self._connect, 1, "bash", "echo b", 60, "dup-key")
        self.assertIn("error", j_diff)

    def test_409_is_retryable_not_terminal(self):
        j = seq.enqueue(self._connect, 1, "bash", "echo x", 60, "k409")
        api = MagicMock()
        api.submit_script.return_value = {"error": True, "http_status": 409, "retryable": True, "detail": "in flight"}
        seq.step(self._connect, lambda: api)
        row = seq.status(self._connect, j["id"])
        self.assertEqual(row["state"], "submitting")
        self.assertEqual(row["attempts"], 1)
        self.assertGreater(row["next_attempt_at"], time.time())

    def test_ambiguous_submission_past_24h_expires_and_unblocks(self):
        j = seq.enqueue(self._connect, 1, "bash", "echo old", 60, "k-old")
        with closing(self._connect()) as c, c:
            c.execute("UPDATE sequence_jobs SET state='submitting', submitted=? WHERE id=?", (time.time() - 86401, j["id"]))
        api = MagicMock()
        seq.step(self._connect, lambda: api)
        row = seq.status(self._connect, j["id"])
        self.assertEqual(row["state"], "expired")
        api.submit_script.assert_not_called()

    def test_cancel_queued_and_native_jobs(self):
        jq = seq.enqueue(self._connect, 1, "bash", "echo q", 60, "kq")
        api = MagicMock()
        res_q = seq.cancel(self._connect, lambda: api, jq["id"])
        self.assertEqual(res_q["state"], "cancelled")
        api.post.assert_not_called()

        jr = seq.enqueue(self._connect, 1, "bash", "echo r", 60, "kr")
        with closing(self._connect()) as c, c:
            c.execute("UPDATE sequence_jobs SET state='running', native_id=42 WHERE id=?", (jr["id"],))
        api.post.return_value = {"status": "cancelled"}
        res_r = seq.cancel(self._connect, lambda: api, jr["id"])
        self.assertEqual(res_r["state"], "cancelled")
        api.post.assert_called_once_with("/tasks/42/cancel", {})

    def test_legacy_table_migration_backfills_lane(self):
        legacy_db = Path(self.tmp.name) / "legacy.db"
        conn_fn = lambda: _row_conn(legacy_db)
        with closing(conn_fn()) as c, c:
            c.execute("CREATE TABLE sequence_jobs (seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL, idem TEXT UNIQUE NOT NULL, payload TEXT NOT NULL, state TEXT NOT NULL, native_id INTEGER, submitted REAL, result TEXT, error TEXT)")
            c.execute("INSERT INTO sequence_jobs(id,idem,payload,state) VALUES('u1','k1','[7,\"bash\",\"hi\",60]','queued')")
        seq.init(conn_fn)
        row = seq.status(conn_fn, "u1")
        self.assertEqual(row["lane"], "device:7")


class ReconcileAndAdapterTests(unittest.TestCase):
    def test_reconcile_recognizes_refused_terminal(self):
        self.assertIn("refused", rec.TERMINAL)

    def test_adapter_rejects_http_scheme(self):
        with self.assertRaises(ValueError):
            RMMZit("/nonexistent.pem", "/nonexistent.token", base_url="http://localhost:8443/api/v1")

    def test_recovery_migration_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "m.db"
            with closing(sqlite3.connect(str(p))) as c, c:
                c.execute("CREATE TABLE jobs (id TEXT PRIMARY KEY, created REAL NOT NULL, state TEXT NOT NULL, result TEXT)")
                c.execute("INSERT INTO jobs VALUES ('j1', 1.0, 'running', NULL)")
                mig.migrate(c)
                mig.migrate(c)
                row = c.execute("SELECT state FROM jobs WHERE id='j1'").fetchone()
                self.assertEqual(row[0], "queued")

    def test_token_verifier_requires_env(self):
        try:
            import jwt  # noqa: F401
            import mcp  # noqa: F401
        except ImportError:
            self.skipTest("jwt/mcp packages not installed in this environment")
        spec = importlib.util.spec_from_file_location("farman_tv_test", str(MCP_DIR / "farman_token_verifier.py"))
        mod = importlib.util.module_from_spec(spec)
        old_issuer = os.environ.pop("FARMAN_OIDC_ISSUER", None)
        old_res = os.environ.pop("FARMAN_MCP_RESOURCE", None)
        try:
            with self.assertRaises(RuntimeError):
                spec.loader.exec_module(mod)
        finally:
            if old_issuer is not None:
                os.environ["FARMAN_OIDC_ISSUER"] = old_issuer
            if old_res is not None:
                os.environ["FARMAN_MCP_RESOURCE"] = old_res


def _row_conn(path):
    c = sqlite3.connect(str(path), timeout=5)
    c.row_factory = sqlite3.Row
    return c


if __name__ == "__main__":
    unittest.main()
