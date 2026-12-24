"""Farman RMMZit adapter: authenticated native REST API client.

Uses TLS verification against the configured RMMZit CA certificate and reads
the dedicated bearer token from systemd credentials (never logged).
"""
import json
import os
import ssl
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse


class RMMZit:
    def __init__(self, certificate, credential, base_url=None):
        self.base = (base_url or os.getenv("FARMAN_RMMZIT_BASE", "https://localhost:8443/api/v1")).rstrip("/")
        parsed = urlparse(self.base)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("FARMAN_RMMZIT_BASE must be an HTTPS URL")
        self.context = ssl.create_default_context(cafile=str(certificate))
        self.credential = Path(credential)
        self.timeout = int(os.getenv("FARMAN_RMMZIT_TIMEOUT", "15"))

    def _token(self) -> str:
        return self.credential.read_text(encoding="utf-8").strip()

    def get(self, path: str):
        request = urllib.request.Request(
            self.base + path,
            headers={"Authorization": "Bearer " + self._token(), "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, context=self.context, timeout=self.timeout) as response:
            return json.load(response)

    def inventory(self):
        return self.get("/devices")

    def task_status(self, task_id: int):
        return self.get("/tasks/" + str(int(task_id)))

    def run_result(self, run_id: int):
        return self.get("/script-runs/" + str(int(run_id)))

    def post(self, path: str, payload: dict, key: str | None = None):
        headers = {
            "Authorization": "Bearer " + self._token(),
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        if key:
            headers["Idempotency-Key"] = key
        request = urllib.request.Request(
            self.base + path,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, context=self.context, timeout=self.timeout) as response:
                raw = response.read()
                return json.loads(raw) if raw else {"status": response.status}
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                detail = json.loads(raw)
            except ValueError:
                detail = raw
            retryable = exc.code in (409, 429) or exc.code >= 500
            ambiguous = exc.code >= 500
            return {
                "error": True,
                "http_status": exc.code,
                "retryable": retryable,
                "ambiguous": ambiguous,
                "detail": detail,
            }
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            # Network or timeout error on POST may have already reached the server:
            # mark as ambiguous and retryable using the same Idempotency-Key.
            return {
                "error": True,
                "http_status": 0,
                "retryable": True,
                "ambiguous": True,
                "detail": type(exc).__name__ + ": " + str(exc),
            }

    def submit_script(
        self, device_id: int, shell: str, script: str, timeout: int, key: str,
        run_as: str | None = None, user: str | None = None,
    ):
        payload = {"kind": "script", "shell": shell, "script": script, "timeout": timeout}
        if run_as:
            payload["run_as"] = run_as
        if user:
            payload["user"] = user
        return self.post("/devices/" + str(int(device_id)) + "/tasks", payload, key)
