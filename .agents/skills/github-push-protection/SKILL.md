---
name: github-push-protection
description: >-
  Verifies that no secrets, API keys, personal access tokens (PATs), private cryptographic keys,
  passwords, sensitive credential files (.env, *.pem, id_rsa), or personal identifiable information (PII)
  are committed or pushed to GitHub repositories. Must be used whenever the agent or user prepares to push,
  commit, create a pull request, or upload files to GitHub.
---

# GitHub Push Protection & Secret Audit

This skill provides a rigorous security checklist and automated audit workflow to prevent accidental leaks of sensitive credentials, tokens, keys, and personal data to GitHub.

---

## When to Activate This Skill

The agent **MUST** activate and execute this skill:
1. Before running any `git push` or `git commit` command.
2. Before calling MCP GitHub tools that write to repositories (`push_files`, `create_or_update_file`, `create_pull_request`).
3. Whenever preparing code to be shared publicly or pushed to remote repositories.

---

## Automated Pre-Push Audit Procedure

Run the built-in audit script to scan staged changes or repository files:

### 1. Scan Staged Git Changes
To audit what is currently staged for commit:
```bash
python3 ~/.agents/skills/github-push-protection/scripts/audit_secrets.py --staged
```

### 2. Scan a Specific Directory or File
To audit a directory or file before committing:
```bash
python3 ~/.agents/skills/github-push-protection/scripts/audit_secrets.py --path <ruta_al_proyecto>
```

---

## Security Verification Checklist

Before uploading or committing, perform this 4-point verification:

### 1. Sensitive Files Check
Ensure these files are **never** tracked and exist in `.gitignore`:
- `.env`, `.env.local`, `.env.*`
- Private keys: `id_rsa`, `id_ed25519`, `*.pem`, `*.key`
- Credentials & tokens: `credentials.json`, `client_secret*.json`, `service_account*.json`, `token.json`
- Package manager auth: `.npmrc` (with `_authToken`), `.pypirc`, `docker/config.json`

Check `.gitignore` and git status:
```bash
git status --ignored
git check-ignore -v .env
```

### 2. API Keys & Token Patterns
Verify that no high-risk patterns are present in git diffs (`git diff --cached`):
- **GitHub:** `ghp_*`, `gho_*`, `github_pat_*`
- **Google / Gemini:** `AIzaSy*`
- **OpenAI:** `sk-proj-*`, `sk-*`
- **Anthropic Claude:** `sk-ant-*`
- **AWS:** `AKIA*`, `ASIA*`, `aws_secret_access_key`
- **Database URIs:** Connection strings containing plaintext passwords (`postgres://user:example_pass@host/...`)
- **JWTs:** Bearer tokens (`eyJ...`)

### 3. Personal Identifiable Information (PII)
Verify that code and commit messages do not expose:
- Personal email addresses (use GitHub no-reply emails: `username@users.noreply.github.com` instead).
- Phone numbers, home addresses, or identification numbers.
- Internal network IPs, private staging domain URLs, or VPN access endpoints.

### 4. Git History & Amending
If an uncommitted secret is detected:
1. Unstage the file: `git reset HEAD <file>`
2. Replace the secret with an environment variable (e.g. `process.env.API_KEY` or `os.getenv("API_KEY")`).
3. Add the sensitive file to `.gitignore`.

If a secret was **already committed locally** (not yet pushed):
```bash
# Remove from last commit
git reset --soft HEAD~1
```

> [!CAUTION]
> If a secret was already pushed to a remote GitHub repository, deleting the file or committing a fix is **NOT** sufficient, as Git preserves history.
> **Action required:** Revoke and rotate the exposed secret immediately at the provider's dashboard (GitHub, Google Cloud, OpenAI, AWS, etc.).

---

## Helper Script Reference
- Audit Script: [`scripts/audit_secrets.py`](./scripts/audit_secrets.py)
