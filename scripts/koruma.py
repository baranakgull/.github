"""Her gün baranakgull repolarını tarar, eksik koruma ve güvenlik ayarlarını ekler.

Ücretsiz planda hesap geneli kural ve şablondan kural kopyalama yok; bu yüzden ayarlar repo repo uygulanır.
GitHub Actions .github/workflows/repo-koruma.yml ile saatlik çalışır. Elle: python koruma.py [--kuru]
"""
import json
import subprocess
import sys

OWNER = "baranakgull"
RULESET = "main-koruma"


def plan(repo: dict, ruleset_names: list[str]) -> list[str]:
    if repo["fork"] or repo["archived"]:
        return []
    if repo["private"]:  # ücretsiz planda private repoya ruleset ve secret scanning konamaz
        return ["dependabot", "settings"]
    return (["ruleset"] if RULESET not in ruleset_names else []) + ["security", "settings"]


def ruleset_body() -> dict:
    return {
        "name": RULESET,
        "target": "branch",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "bypass_actors": [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}],
        "rules": [
            {"type": "deletion"},
            {"type": "non_fast_forward"},
            {"type": "required_signatures"},
            {"type": "pull_request", "parameters": {
                "required_approving_review_count": 0, "dismiss_stale_reviews_on_push": False,
                "require_code_owner_review": False, "require_last_push_approval": False,
                "required_review_thread_resolution": False, "allowed_merge_methods": ["squash", "merge", "rebase"]}},
        ],
    }


def gh(*args: str, body: dict | None = None) -> str:
    r = subprocess.run(["gh", "api", *args] + (["--input", "-"] if body else []),
                       input=json.dumps(body) if body else None, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(f"gh api {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def apply(repo: dict, step: str) -> None:
    full = f"repos/{OWNER}/{repo['name']}"
    if step == "ruleset":
        gh("-X", "POST", f"{full}/rulesets", body=ruleset_body())
    elif step in ("security", "dependabot"):
        gh("-X", "PUT", f"{full}/vulnerability-alerts")
        gh("-X", "PUT", f"{full}/automated-security-fixes")
        if step == "security":
            gh("-X", "PUT", f"{full}/private-vulnerability-reporting")
            gh("-X", "PATCH", full, body={"security_and_analysis": {
                "secret_scanning": {"status": "enabled"},
                "secret_scanning_push_protection": {"status": "enabled"}}})
            try:  # CodeQL varsayılan kurulum; desteklenen dil yoksa GitHub reddeder
                gh("-X", "PATCH", f"{full}/code-scanning/default-setup", body={"state": "configured"})
            except RuntimeError:
                pass
    elif step == "settings":
        gh("-X", "PATCH", full, body={"delete_branch_on_merge": True})


def main() -> int:
    dry = "--kuru" in sys.argv
    repos = json.loads(gh("user/repos?per_page=100&affiliation=owner"))
    failed = 0
    for repo in repos:
        names = [] if repo["private"] else [r["name"] for r in json.loads(gh(f"repos/{OWNER}/{repo['name']}/rulesets"))]
        for step in plan(repo, names):
            print(f"{repo['name']}: {step}")
            if not dry:
                try:
                    apply(repo, step)
                except RuntimeError as e:
                    failed += 1
                    print(f"  HATA {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
