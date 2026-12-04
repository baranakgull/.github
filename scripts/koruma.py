"""Her saat baranakgull repolarını tarar, eksik koruma ve güvenlik ayarlarını ekler.

Ücretsiz planda hesap geneli kural ve şablondan kural kopyalama yok; bu yüzden ayarlar repo repo uygulanır.
Eksik CI, Dependabot ve Scorecard dosyalarını ve eski paylaşılan workflow pin'lerini tek bir PR ile tamamlar.
GitHub Actions .github/workflows/repo-koruma.yml ile saatlik çalışır. Elle: python koruma.py [--kuru]
"""
import base64
import json
import re
import subprocess
import sys

OWNER = "baranakgull"
RULESET = "main-koruma"
DAL = "otomatik/ci-standart"
PAYLASILAN = re.compile(r"(baranakgull/\.github/\.github/workflows/[\w-]+\.yml@)[0-9a-f]{40}")

CI = """name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

# The called workflow cannot get more than this; Security needs pull-requests: read for gitleaks
permissions:
  contents: read
  pull-requests: read

concurrency:
  group: ci-${{{{ github.ref }}}}
  cancel-in-progress: true

jobs:
  ci:
    uses: baranakgull/.github/.github/workflows/{eko}-ci.yml@{pin} # main
"""

DEPENDABOT = """version: 2
updates:
  - package-ecosystem: {paket}
    directory: /
    schedule:
      interval: weekly
    cooldown:
      default-days: 7
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
    cooldown:
      default-days: 7
"""

SCORECARD = """name: Scorecard

on:
  branch_protection_rule:
  schedule:
    - cron: "23 5 * * 1"
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  analysis:
    name: Scorecard
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      actions: read
      security-events: write  # sonucu Security > Code scanning sekmesine yükler
      id-token: write  # sonucu scorecard.dev'e yayımlar (rozet)
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: ossf/scorecard-action@23f22cd43608bae7a1f1fa2603d7314dee9538a5 # v2.6.0
        with:
          results_file: results.sarif
          results_format: sarif
          publish_results: true
      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        with:
          name: scorecard
          path: results.sarif
          retention-days: 5
      - uses: github/codeql-action/upload-sarif@915412ff23e8b7659517e607487dbeae018f2934 # v4.39.5
        with:
          sarif_file: results.sarif
"""


def ekosistem(dosyalar: set[str]) -> str | None:
    if {"pyproject.toml", "uv.lock"} <= dosyalar:
        return "python"
    if {"package.json", "package-lock.json"} <= dosyalar:
        return "node"
    return None


def standart_dosyalar(eko: str | None, private: bool, mevcut: set[str], pin: str) -> dict[str, str]:
    """Eksik standart dosyalar; var olan dosyaya dokunulmaz."""
    if eko is None:
        return {}
    dosyalar = {}
    if not any(p.startswith(".github/workflows/") for p in mevcut):
        dosyalar[".github/workflows/ci.yml"] = CI.format(eko=eko, pin=pin)
    if ".github/dependabot.yml" not in mevcut:
        dosyalar[".github/dependabot.yml"] = DEPENDABOT.format(paket="uv" if eko == "python" else "npm")
    if not private and ".github/workflows/scorecard.yml" not in mevcut:  # Scorecard yalnız public repoda yayımlar
        dosyalar[".github/workflows/scorecard.yml"] = SCORECARD
    return dosyalar


def yeni_pin(metin: str, pin: str) -> str | None:
    yeni = PAYLASILAN.sub(rf"\g<1>{pin}", metin)
    return None if yeni == metin else yeni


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


def var_mi(*args: str) -> bool:
    try:
        gh(*args)
        return True
    except RuntimeError:  # 404: yok
        return False


def tamamla(repo: dict, pin: str, dry: bool) -> list[str]:
    """Eksik standart dosyaları ve eski pin'leri DAL üzerinde tek PR ile düzeltir; değişen yolları döndürür."""
    full, base = f"repos/{OWNER}/{repo['name']}", repo["default_branch"]
    if repo["fork"] or repo["archived"] or not repo["size"] or var_mi(f"{full}/git/ref/heads/{DAL}"):
        return []  # boş repo ya da önceki PR hâlâ açık (kapatılan PR'ın dalını silmek yeniden açtırır)
    kok = {i["path"] for i in json.loads(gh(f"{full}/contents?ref={base}"))}
    wf = json.loads(gh(f"{full}/contents/.github/workflows?ref={base}")) if var_mi(
        f"{full}/contents/.github/workflows?ref={base}") else []
    mevcut = {i["path"] for i in wf} | (
        {".github/dependabot.yml"} if var_mi(f"{full}/contents/.github/dependabot.yml?ref={base}") else set())
    yazilacak = {p: (t, None) for p, t in standart_dosyalar(ekosistem(kok), repo["private"], mevcut, pin).items()}
    for i in wf:
        if i["name"].endswith((".yml", ".yaml")):
            f = json.loads(gh(f"{full}/contents/{i['path']}?ref={base}"))
            yeni = yeni_pin(base64.b64decode(f["content"]).decode("utf-8"), pin)
            if yeni:
                yazilacak[i["path"]] = (yeni, f["sha"])
    if yazilacak and not dry:
        head = json.loads(gh(f"{full}/git/ref/heads/{base}"))["object"]["sha"]
        gh("-X", "POST", f"{full}/git/refs", body={"ref": f"refs/heads/{DAL}", "sha": head})
        for path, (metin, sha) in yazilacak.items():
            gh("-X", "PUT", f"{full}/contents/{path}", body={
                "message": f"ci: {'update' if sha else 'add'} {path}", "branch": DAL,
                "content": base64.b64encode(metin.encode("utf-8")).decode()} | ({"sha": sha} if sha else {}))
        gh("-X", "POST", f"{full}/pulls", body={
            "title": "ci: standard CI and security files", "head": DAL, "base": base,
            "body": "Opened by the hourly `repo-koruma` workflow in baranakgull/.github.\n\n"
                    "Adds missing CI, Dependabot or Scorecard files and moves shared workflow pins to "
                    f"`{pin}`.\n\n" + "\n".join(f"- `{p}`" for p in yazilacak)})
    return list(yazilacak)


def main() -> int:
    dry = "--kuru" in sys.argv
    repos = json.loads(gh("user/repos?per_page=100&affiliation=owner"))
    # paylaşılan CI'ı değiştiren son commit; README veya koruma değişiklikleri PR açtırmaz
    son = [json.loads(gh(f"repos/{OWNER}/.github/commits?path=.github/workflows/{w}-ci.yml&per_page=1"))[0]
           for w in ("python", "node")]
    pin = max(son, key=lambda c: c["commit"]["committer"]["date"])["sha"]
    failed = 0
    for repo in repos:
        try:
            names = [] if repo["private"] else [
                r["name"] for r in json.loads(gh(f"repos/{OWNER}/{repo['name']}/rulesets"))]
            for step in plan(repo, names):
                print(f"{repo['name']}: {step}")
                if not dry:
                    apply(repo, step)
            for path in tamamla(repo, pin, dry):
                print(f"{repo['name']}: PR {path}")
        except RuntimeError as e:
            failed += 1
            print(f"  HATA {repo['name']}: {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
