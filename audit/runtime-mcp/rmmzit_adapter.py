"""Farman RMMZit adapter v0.1.0: authenticated read-only inventory."""
import json
import ssl
import urllib.request
import urllib.error
from pathlib import Path
import os

class RMMZit:
    def __init__(self, certificate, credential):
        self.context = ssl.create_default_context(cafile=certificate)
        self.credential = Path(credential)
        self.base = "https://localhost:8443/api/v1"
    def get(self, path):
        token = self.credential.read_text().strip()
        request = urllib.request.Request(self.base + path,
            headers={"Authorization": "Bearer " + token, "Accept": "application/json"})
        with urllib.request.urlopen(request, context=self.context, timeout=15) as response:
            return json.load(response)
    def inventory(self):
        return self.get("/devices")
    def task_status(self, task_id: int):
        return self.get("/tasks/" + str(int(task_id)))
    def run_result(self, run_id: int):
        return self.get("/script-runs/" + str(int(run_id)))

    def post(self, path, payload, key=None):
        headers={"Authorization":"Bearer "+self.credential.read_text().strip(),"Accept":"application/json","Content-Type":"application/json"}
        if key: headers["Idempotency-Key"]=key
        request=urllib.request.Request(self.base+path,data=json.dumps(payload).encode(),headers=headers,method="POST")
        try:
            with urllib.request.urlopen(request,context=self.context,timeout=15) as response:
                raw=response.read()
                return json.loads(raw) if raw else {"status":response.status}
        except urllib.error.HTTPError as exc:
            raw=exc.read().decode("utf-8",errors="replace")
            try:
                detail=json.loads(raw)
            except ValueError:
                detail=raw
            return {"error":True,"http_status":exc.code,"detail":detail}
    def submit_script(self, device_id, shell, script, timeout, key):
        return self.post("/devices/"+str(int(device_id))+"/tasks",{"kind":"script","shell":shell,"script":script,"timeout":timeout},key)
