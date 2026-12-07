# Pre-Commit Secret Shield Pack

Drop-in defense kit for **EP-06: How Hackers Steal API Keys & Machine Identities in Seconds**.

## 60-Second Install (Blocks Secret Leaks Before `git push`)

```bash
# 1. Copy `.gitignore`, `.pre-commit-config.yaml`, and `.gitleaks.toml` into your repo root
# 2. Install pre-commit and activate the hook
pip install pre-commit
pre-commit install

# 3. Audit your entire repo right now
pre-commit run --all-files
```

## Emergency 3-Step Recovery (If You Already Pushed a Secret)
1. **Revoke & Rotate Immediately:** Assume any key pushed to a public repo is compromised within seconds. Revoke first, ask questions second.
2. **Scrub Commit History:** Use `git filter-repo --invert-paths --path .env` and force-push (`git push --force --all`), then invalidate GitHub caches.
3. **Eliminate Static Keys:** Migrate CI/CD workflows to short-lived **OIDC federated tokens** (AWS IAM OIDC / GCP Workload Identity / Vault) so zero long-lived secrets sit on disk.
