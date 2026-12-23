---
name: github-access
version: 1.0.0
description: Use an authorized central build host for GitHub repository access.
---
# GitHub access
Use the configured build host and service identity. Read the deployment-local access record for host, account and workspace. Verify `gh auth status` and `git ls-remote` under that identity. Clone only the required repository; confirm canonical repository and branch before changes. For expired authentication, use `gh auth login --hostname github.com --git-protocol https --web` followed by `gh auth setup-git` under the same identity; the account owner approves device login. Never print tokens or expose shared credentials to untrusted jobs. Archived repositories are reference-only. Do not infer write acceptance from API permission metadata. Container executors require separate validation. Preserve deployment-local configuration and registered skills during upgrades. This portable source contains no deployment credentials or private inventory.
