---
name: github-access
version: 1.0.0
description: Central GitHub access through Build Host for authorized AI-LAB projects.
---
# GitHub access
Use Farman build-host device Build Host. Run Git and gh under `sudo -H -u build-service-account` using existing HTTPS authentication for khosravimm. Workspace `INTERNAL_RUNNER_WORKSPACE/`. Verify with `gh auth status` and `git ls-remote` under that identity. Clone only the required repository; confirm canonical repo and branch before changes. If auth expires, use gh auth login --hostname github.com --git-protocol https --web and gh auth setup-git under the same identity; owner approves device login. Never print tokens or expose shared credentials to untrusted jobs. 58 repos accessible (24 private) on 2026-12-23; push permission reported, not tested; archived repos read-only. Container runners not validated. Farman canonical repo khosravimm/farman-rmm; farman-legacy clone is reference only. Documentation: Build Host /opt/ai-lab/docs/github-access-v1.0.0.md.
