#!/usr/bin/env python3
import sys
import re
import os
import subprocess
import argparse

# High-confidence secret detection patterns
SECRET_PATTERNS = [
    # GitHub Tokens
    (r'(?i)gh[pousr]_[A-Za-z0-9_]{36,255}', 'GitHub Personal Access / OAuth Token'),
    (r'(?i)github_pat_[A-Za-z0-9_]{82}', 'GitHub Fine-grained Personal Access Token'),
    
    # Google / Gemini
    (r'AIzaSy[A-Za-z0-9_-]{33}', 'Google / Gemini API Key'),
    
    # OpenAI & Anthropic
    (r'sk-proj-[A-Za-z0-9_\-]{20,}', 'OpenAI Project API Key'),
    (r'sk-ant-api[0-9]{2}-[A-Za-z0-9_\-]{20,}', 'Anthropic Claude API Key'),
    (r'(?i)sk-[A-Za-z0-9]{32,}', 'Generic AI API Secret Key (OpenAI/similar)'),
    
    # AWS
    (r'(?:A3T[A-Z0-9]|AKIA|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ASIA)[A-Z0-9]{16}', 'AWS Access Key ID'),
    (r'(?i)aws_secret_access_key\s*[:=]\s*["\']?[A-Za-z0-9/+=]{40}["\']?', 'AWS Secret Access Key'),
    
    # Stripe
    (r'(?i)sk_live_[0-9a-zA-Z]{24,}', 'Stripe Live Secret Key'),
    (r'(?i)rk_live_[0-9a-zA-Z]{24,}', 'Stripe Restricted Secret Key'),
    
    # Slack
    (r'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}[a-zA-Z0-9-]*', 'Slack Token'),
    
    # Hugging Face
    (r'hf_[A-Za-z0-9]{34,}', 'Hugging Face User Access Token'),
    
    # Private Keys & Certificates
    (r'-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----', 'Cryptographic Private Key'),
    
    # Database Connection Strings with Passwords
    (r'(?i)(?:postgres|postgresql|mysql|mongodb|redis):\/\/[a-zA-Z0-9_-]+:[^@\s"\'`<>]+@[a-zA-Z0-9_.\-]+(?::[0-9]+)?', 'Database Connection URI with Password'),
    
    # Generic Tokens & Passwords in Assignments
    (r'(?i)(?:api_key|apikey|secret_key|secret|auth_token|access_token|password|passwd|client_secret)\s*[:=]\s*["\']([a-zA-Z0-9_\-\.\/+=]{12,})["\']', 'Generic Secret / Password Assignment'),
]

# Forbidden / Sensitive filenames that should never be tracked
SENSITIVE_FILES = [
    r'^\.env(?:\..*)?$',
    r'^id_rsa(?:\..*)?$',
    r'^id_ed25519(?:\..*)?$',
    r'^.*\.pem$',
    r'^.*\.key$',
    r'^credentials\.json$',
    r'^client_secret.*\.json$',
    r'^service_account.*\.json$',
    r'^\.npmrc$',
    r'^\.pypirc$',
]

def mask_secret(secret_str: str) -> str:
    """Mask string showing only first 3 and last 3 chars for security."""
    s = secret_str.strip('\'"')
    if len(s) <= 8:
        return '***'
    return f"{s[:3]}...{s[-3:]}"

def audit_file_content(filepath: str, content: str):
    issues = []
    lines = content.splitlines()
    for line_idx, line in enumerate(lines, start=1):
        # Skip pure comments or benign placeholders
        stripped = line.strip()
        if stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('*'):
            # Allow common example templates
            if any(dummy in stripped.lower() for dummy in ['your_api_key', 'example', 'placeholder', 'dummy', 'xxxx']):
                continue

        for regex, name in SECRET_PATTERNS:
            match = re.search(regex, line)
            if match:
                matched_text = match.group(0)
                # Ignore common harmless dummy values
                if any(dummy in matched_text.lower() for dummy in ['your_', 'dummy', 'example', 'placeholder', '<your', 'insert_here', 'todo']):
                    continue
                issues.append({
                    'file': filepath,
                    'line': line_idx,
                    'type': name,
                    'preview': mask_secret(matched_text),
                    'full_line': line.strip()[:100]
                })
    return issues

def audit_filename(filepath: str):
    filename = os.path.basename(filepath)
    for pattern in SENSITIVE_FILES:
        if re.match(pattern, filename, re.IGNORECASE):
            return f"Sensitive file tracked: {filepath} (matches pattern {pattern})"
    return None

def check_git_staged():
    issues = []
    try:
        # Check staged file names
        res = subprocess.run(['git', 'diff', '--cached', '--name-only'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            return None, "Not a git repo or git error"
        staged_files = res.stdout.strip().splitlines()
        for f in staged_files:
            file_issue = audit_filename(f)
            if file_issue:
                issues.append({'file': f, 'line': 0, 'type': 'Sensitive File', 'preview': file_issue, 'full_line': f})

        # Check staged diff
        diff_res = subprocess.run(['git', 'diff', '--cached', '-U0'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        current_file = None
        for line in diff_res.stdout.splitlines():
            if line.startswith('+++ b/'):
                current_file = line[6:]
            elif line.startswith('+') and not line.startswith('+++'):
                added_line = line[1:]
                for regex, name in SECRET_PATTERNS:
                    match = re.search(regex, added_line)
                    if match:
                        matched_text = match.group(0)
                        if any(dummy in matched_text.lower() for dummy in ['your_', 'dummy', 'example', 'placeholder', '<your']):
                            continue
                        issues.append({
                            'file': current_file or 'Unknown',
                            'line': 0,
                            'type': name,
                            'preview': mask_secret(matched_text),
                            'full_line': added_line.strip()[:100]
                        })
    except Exception as e:
        return None, str(e)

    return issues, None

def main():
    parser = argparse.ArgumentParser(description="Audit files and git diffs for leaked secrets, API keys, and sensitive tokens.")
    parser.add_argument('--staged', action='store_true', help="Audit git staged changes (git diff --cached)")
    parser.add_argument('--path', type=str, help="Audit a specific file or directory recursively")
    args = parser.parse_args()

    found_issues = []

    if args.staged:
        issues, err = check_git_staged()
        if err:
            print(f"[-] Error checking git staged: {err}")
            sys.exit(2)
        found_issues.extend(issues)
    elif args.path:
        target = os.path.abspath(args.path)
        if os.path.isfile(target):
            file_issue = audit_filename(target)
            if file_issue:
                found_issues.append({'file': target, 'line': 0, 'type': 'Sensitive File', 'preview': file_issue, 'full_line': target})
            try:
                with open(target, 'r', encoding='utf-8', errors='ignore') as f:
                    found_issues.extend(audit_file_content(target, f.read()))
            except Exception as e:
                print(f"[-] Could not read {target}: {e}")
        elif os.path.isdir(target):
            for root, dirs, files in os.walk(target):
                # skip git and node_modules
                dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', '.venv', 'venv']]
                for file in files:
                    full_path = os.path.join(root, file)
                    file_issue = audit_filename(full_path)
                    if file_issue:
                        found_issues.append({'file': full_path, 'line': 0, 'type': 'Sensitive File', 'preview': file_issue, 'full_line': full_path})
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                            found_issues.extend(audit_file_content(full_path, f.read()))
                    except Exception:
                        pass
    else:
        # Default: check staged changes first, fallback to directory if not staged
        issues, err = check_git_staged()
        if not err and issues is not None:
            found_issues.extend(issues)
        else:
            parser.print_help()
            sys.exit(0)

    if found_issues:
        print("\n" + "=" * 60)
        print("  [!] SECURITY ALERT: POTENTIAL SECRETS / PII DETECTED")
        print("=" * 60)
        for issue in found_issues:
            loc = f"{issue['file']}:{issue['line']}" if issue['line'] > 0 else issue['file']
            print(f" -> [{issue['type']}] in {loc}")
            print(f"    Match (masked): {issue['preview']}")
            print(f"    Line context:   {issue['full_line']}\n")
        print("[!] DO NOT PUSH OR COMMIT TO GITHUB UNTIL RESOLVED!")
        print("    1. Remove the secrets from the files or git index.")
        print("    2. Move secrets to environment variables or a .gitignore'd .env file.")
        print("    3. If committed, revoke and rotate the affected API keys immediately.")
        sys.exit(1)
    else:
        print("[+] Audit passed: No leaked secrets, tokens, or sensitive files found.")
        sys.exit(0)

if __name__ == '__main__':
    main()
